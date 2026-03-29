# 轻量级Agent框架

不依赖开源agent框架，支持从文件系统动态加载Skills，适用于内网环境。

## 项目结构

```
retail_agent/
├── agent_core.py              # Agent核心框架
├── skills/                    # Skills目录
│   ├── __init__.py
│   ├── query_maturing_customers.py      # 查询到期客户
│   ├── analyze_customer_profile.py      # 分析客户特征
│   ├── recommend_products.py            # 产品推荐
│   └── generate_marketing_strategy.py   # 营销策略
├── example_manual_agent.py    # 手动规划示例
├── example_llm_agent.py       # LLM规划示例
├── run_example.py             # 快速运行脚本
└── README.md
```

## 快速开始

### 1. 手动规划模式（不使用LLM）

```bash
python example_manual_agent.py
```

或使用快速启动脚本：
```bash
python run_example.py
# 选择 1
```

### 2. LLM智能规划模式（需要Ollama）

首先安装Ollama并下载模型：
```bash
# 安装Ollama: https://ollama.ai/download

# 下载模型
ollama pull qwen3:0.6b
```

然后运行：
```bash
python example_llm_agent.py
```

或使用快速启动脚本：
```bash
python run_example.py
# 选择 2
```

### 3. 查看已加载的Skills

```bash
python run_example.py
# 选择 3
```

## 核心特性

- **零依赖框架**：不依赖LangChain、LangGraph等agent框架
- **动态Skill加载**：从文件系统动态加载Python模块作为Skills
- **内存管理**：内置Agent记忆系统，支持上下文传递
- **双模式运行**：支持手动规划和LLM自动规划
- **内网友好**：纯Python实现，无需外网连接

## 自定义Skill

创建新的Skill只需继承`Skill`基类：

```python
from agent_core import Skill

class MyCustomSkill(Skill):
    """自定义Skill描述"""
    
    parameters = {
        'type': 'object',
        'properties': {
            'param1': {
                'type': 'string',
                'description': '参数1'
            }
        },
        'required': ['param1']
    }
    
    def execute(self, param1: str) -> dict:
        # 实现你的业务逻辑
        return {"result": f"处理结果: {param1}"}
```

将文件保存到`skills/`目录下即可自动加载。

## 示例场景

查询理财产品到期客户并推荐产品：

1. 查询未来7天内到期的客户
2. 分析客户群体特征（资产、风险偏好等）
3. 基于特征推荐合适产品
4. 生成营销策略

## 运行结果

执行后会生成JSON结果文件：
- `agent_result_manual.json` - 手动模式结果
- `agent_result_llm.json` - LLM模式结果

---

## LangGraph + Ollama 示例

如果你想使用LangGraph框架调用Ollama本地模型，可以运行：

```bash
# 安装依赖
pip install -r requirements_langgraph.txt

# 确保Ollama服务已启动
ollama pull qwen3:0.6b

# 运行示例
python langgraph_ollama_example.py
```

### 示例特点

- **完整图结构**：展示LangGraph的状态图构建
- **LLM决策节点**：使用Ollama进行动态决策
- **工具执行节点**：根据LLM决策调用相应工具
- **条件边**：智能判断是否继续执行
- **简化版示例**：展示固定流程的线性图

### 架构对比

| 特性 | 自研框架 | LangGraph框架 |
|------|---------|---------------|
| 依赖 | 无第三方框架依赖 | langgraph, langchain-ollama |
| 复杂度 | 轻量，易于理解 | 功能强大，学习曲线稍陡 |
| 灵活性 | 完全可控 | 遵循框架规范 |
| 适用场景 | 内网环境，简单任务 | 复杂工作流，团队协作 |
