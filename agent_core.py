"""
轻量级 Agent 框架 - 不依赖第三方agent框架
支持从文件系统动态加载 Skills
适用于内网环境
"""
import importlib.util
import json
import os
import sys
from typing import Any, Dict, List, Optional
from pathlib import Path
import hashlib
import time


class Skill:
    """Skill 基类,所有自定义Skill都应该继承此类"""
    
    def __init__(self):
        self.name = self.__class__.__name__
        self.description = getattr(self, '__doc__', 'No description')
        self.parameters = getattr(self, 'parameters', {})
    
    def execute(self, **kwargs) -> Any:
        """执行skill的核心逻辑,子类必须实现"""
        raise NotImplementedError("Subclasses must implement execute method")
    
    def validate_parameters(self, params: Dict) -> bool:
        """验证参数是否符合要求"""
        if not self.parameters:
            return True
        required_keys = self.parameters.get('required', [])
        for key in required_keys:
            if key not in params:
                return False
        return True


class SkillLoader:
    """Skill加载器 - 从文件系统动态加载Python模块"""
    
    def __init__(self, skill_dir: str = None):
        self.skill_dir = Path(skill_dir) if skill_dir else Path(__file__).parent / "skills"
        self.skill_dir.mkdir(exist_ok=True)
        self.loaded_skills: Dict[str, Skill] = {}
    
    def load_skill(self, skill_name: str, skill_path: str = None) -> Skill:
        """
        加载单个skill
        
        Args:
            skill_name: skill名称
            skill_path: skill文件路径(可选)
        
        Returns:
            Skill实例
        """
        if skill_path is None:
            skill_path = self.skill_dir / f"{skill_name}.py"
        else:
            skill_path = Path(skill_path)
        
        if not skill_path.exists():
            raise FileNotFoundError(f"Skill file not found: {skill_path}")
        
        # 动态加载模块
        spec = importlib.util.spec_from_file_location(skill_name, skill_path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load skill from {skill_path}")
        
        module = importlib.util.module_from_spec(spec)
        sys.modules[skill_name] = module
        spec.loader.exec_module(module)
        
        # 查找Skill子类
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if (isinstance(attr, type) and 
                issubclass(attr, Skill) and 
                attr is not Skill):
                skill_instance = attr()
                self.loaded_skills[skill_name] = skill_instance
                print(f"[SkillLoader] Loaded skill: {skill_name}")
                return skill_instance
        
        raise ValueError(f"No Skill subclass found in {skill_path}")
    
    def load_all_skills(self) -> Dict[str, Skill]:
        """加载skill目录下所有skills"""
        skill_files = list(self.skill_dir.glob("*.py"))
        
        # 跳过__init__.py
        skill_files = [f for f in skill_files if f.name != "__init__.py"]
        
        for skill_file in skill_files:
            skill_name = skill_file.stem
            try:
                self.load_skill(skill_name, skill_file)
            except Exception as e:
                print(f"[SkillLoader] Failed to load {skill_name}: {e}")
        
        return self.loaded_skills
    
    def get_skill(self, skill_name: str) -> Optional[Skill]:
        """获取已加载的skill"""
        return self.loaded_skills.get(skill_name)
    
    def list_skills(self) -> List[Dict]:
        """列出所有已加载的skills信息"""
        return [
            {
                "name": skill.name,
                "description": skill.description,
                "parameters": skill.parameters
            }
            for skill in self.loaded_skills.values()
        ]


class AgentMemory:
    """Agent记忆系统 - 存储上下文和中间结果"""
    
    def __init__(self, max_size: int = 1000):
        self.memory: Dict[str, Any] = {}
        self.max_size = max_size
        self.history: List[Dict] = []
    
    def set(self, key: str, value: Any) -> None:
        """存储键值对"""
        if len(self.memory) >= self.max_size:
            # 简单的LRU: 删除最早的key
            oldest_key = next(iter(self.memory))
            del self.memory[oldest_key]
        self.memory[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取值"""
        return self.memory.get(key, default)
    
    def add_history(self, step: str, tool: str, input_data: Any, output: Any) -> None:
        """添加执行历史"""
        self.history.append({
            "step": step,
            "tool": tool,
            "input": input_data,
            "output": output,
            "timestamp": time.time()
        })
    
    def get_history(self, limit: int = 10) -> List[Dict]:
        """获取执行历史"""
        return self.history[-limit:]
    
    def clear(self) -> None:
        """清空记忆"""
        self.memory.clear()
        self.history.clear()


class Agent:
    """Agent 核心类 - 不依赖第三方框架"""
    
    def __init__(self, 
                 skill_loader: SkillLoader = None,
                 llm_client = None,
                 memory: AgentMemory = None):
        self.skill_loader = skill_loader or SkillLoader()
        self.llm_client = llm_client
        self.memory = memory or AgentMemory()
        self.system_prompt = self._build_system_prompt()
    
    def _build_system_prompt(self) -> str:
        """构建系统提示词,包含可用工具信息"""
        skills_info = self.skill_loader.list_skills()
        
        tools_desc = "\n".join([
            f"{i+1}. {skill['name']}\n"
            f"   描述: {skill['description']}\n"
            f"   参数: {json.dumps(skill['parameters'], ensure_ascii=False)}\n"
            for i, skill in enumerate(skills_info)
        ])
        
        prompt = f"""
你是一个智能Agent的决策中枢,能够根据用户问题选择合适的工具来完成任务。

你的职责:
1. 根据用户问题判断是否需要调用工具。
2. 如果需要调用工具,必须输出严格JSON格式的执行计划。
3. 只能输出JSON,不要有任何其他文字说明。

当前可用工具如下:

{tools_desc}

如果需要调用工具,必须输出如下结构:

{{
  "plan": [
    {{
      "step": 1,
      "tool": "工具名称",
      "arguments": {{参数}}
    }}
  ]
}}

参数说明:
- step: 执行步骤编号(从1开始)
- tool: 工具名称
- arguments: 工具参数,可以使用"stepX_output"引用上一步的输出

如果问题可以直接回答,不需要调用工具,则输出:

{{
  "final_answer": "你的回答"
}}

重要规则:
1. 输出必须是有效的JSON格式,可以直接用json.loads()解析
2. 字符串必须用双引号
3. 不允许有尾逗号
4. 不允许有注释
"""
        return prompt
    
    def parse_arguments(self, arguments: Dict, memory: AgentMemory) -> Dict:
        """解析参数,处理stepX_output引用"""
        parsed = {}
        for key, value in arguments.items():
            if isinstance(value, str) and value.startswith("step"):
                step_output = memory.get(value)
                if step_output is not None:
                    parsed[key] = step_output
                else:
                    parsed[key] = value
            else:
                parsed[key] = value
        return parsed
    
    def execute_plan(self, plan: List[Dict]) -> Dict:
        """执行工具调用计划"""
        results = {}
        
        for step_info in plan:
            step_num = step_info["step"]
            tool_name = step_info["tool"]
            arguments = step_info.get("arguments", {})
            
            print(f"\n{'='*60}")
            print(f"执行 Step {step_num}: {tool_name}")
            print(f"参数: {arguments}")
            print('='*60)
            
            # 解析参数
            parsed_args = self.parse_arguments(arguments, self.memory)
            print(f"解析后参数: {parsed_args}")
            
            # 获取skill
            skill = self.skill_loader.get_skill(tool_name)
            if skill is None:
                raise ValueError(f"Tool not found: {tool_name}")
            
            # 验证参数
            if not skill.validate_parameters(parsed_args):
                raise ValueError(f"Invalid parameters for {tool_name}")
            
            # 执行skill
            try:
                result = skill.execute(**parsed_args)
                output_key = f"step{step_num}_output"
                self.memory.set(output_key, result)
                results[output_key] = result
                
                # 添加历史
                self.memory.add_history(
                    step=f"step{step_num}",
                    tool=tool_name,
                    input_data=parsed_args,
                    output=result
                )
                
                print(f"✓ 执行成功")
                print(f"结果: {result}")
                
            except Exception as e:
                print(f"✗ 执行失败: {e}")
                raise
        
        return results
    
    def parse_llm_output(self, llm_output: str) -> Dict:
        """解析LLM输出,提取JSON"""
        import re
        
        # 提取JSON部分
        match = re.search(r'\{.*\}', llm_output, re.DOTALL)
        if not match:
            raise ValueError("No JSON found in LLM output")
        
        json_str = match.group(0)
        
        # 清理JSON
        json_str = json_str.replace("'", '"')  # 替换单引号
        json_str = re.sub(r',\s*}', '}', json_str)  # 去除尾逗号
        json_str = re.sub(r',\s*\]', ']', json_str)
        
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON: {e}\nJSON string: {json_str}")
    
    def plan_with_llm(self, user_query: str) -> Dict:
        """使用LLM进行决策规划"""
        if self.llm_client is None:
            raise RuntimeError("LLM client not configured")
        
        prompt = self.system_prompt + f"\n\n用户问题: {user_query}"
        
        try:
            # 假设llm_client有一个chat方法
            response = self.llm_client.chat(
                messages=[{"role": "user", "content": prompt}]
            )
            llm_output = response.get("content", str(response))
            
            print(f"\nLLM输出:\n{llm_output}")
            
            return self.parse_llm_output(llm_output)
            
        except Exception as e:
            print(f"LLM planning failed: {e}")
            raise
    
    def run(self, 
            user_query: str, 
            use_llm: bool = False,
            manual_plan: List[Dict] = None) -> Dict:
        """
        运行Agent
        
        Args:
            user_query: 用户问题
            use_llm: 是否使用LLM进行规划
            manual_plan: 手动指定的执行计划(不使用LLM时)
        
        Returns:
            执行结果
        """
        print(f"\n{'#'*60}")
        print(f"Agent 开始执行")
        print(f"用户问题: {user_query}")
        print(f"使用LLM规划: {use_llm}")
        print(f"{'#'*60}\n")
        
        # 清空之前的历史
        self.memory.history.clear()
        
        # 获取执行计划
        if use_llm:
            plan_data = self.plan_with_llm(user_query)
        elif manual_plan:
            plan_data = {"plan": manual_plan}
        else:
            raise ValueError("Either use_llm=True or provide manual_plan")
        
        # 检查是否直接回答
        if "final_answer" in plan_data:
            print(f"\n最终答案: {plan_data['final_answer']}")
            return {"final_answer": plan_data['final_answer']}
        
        # 执行计划
        results = self.execute_plan(plan_data["plan"])
        
        print(f"\n{'#'*60}")
        print(f"Agent 执行完成")
        print(f"执行步骤数: {len(self.memory.history)}")
        print(f"{'#'*60}\n")
        
        return results


def create_agent(skill_dir: str = "skills", llm_client = None) -> Agent:
    """创建Agent实例的便捷函数"""
    loader = SkillLoader(skill_dir)
    loader.load_all_skills()
    
    return Agent(
        skill_loader=loader,
        llm_client=llm_client
    )
