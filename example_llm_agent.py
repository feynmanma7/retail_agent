"""
Agent使用示例 - LLM规划模式
使用本地大模型进行决策规划
"""
import json
from agent_core import create_agent
from ollama import chat


class OllamaLLMClient:
    """Ollama LLM客户端封装"""
    
    def __init__(self, model: str = "qwen3:0.6b"):
        self.model = model
    
    def chat(self, messages: list) -> dict:
        """调用Ollama API"""
        response = chat(
            model=self.model,
            messages=messages
        )
        return {
            "content": response.message.content
        }


def main():
    """主函数 - 演示LLM规划模式"""
    print("=" * 80)
    print("Agent 示例 - LLM智能规划模式")
    print("=" * 80)
    
    # 创建Ollama客户端
    print("\n初始化Ollama客户端...")
    llm_client = OllamaLLMClient(model="qwen3:0.6b")
    
    # 创建Agent实例
    print("加载Skills...")
    agent = create_agent(skill_dir="skills", llm_client=llm_client)
    
    # 打印已加载的skills
    print("\n已加载的Skills:")
    for skill_info in agent.skill_loader.list_skills():
        print(f"  - {skill_info['name']}: {skill_info['description']}")
    
    # 用户问题
    user_query = "请帮我查询一周内有理财产品到期的客户，看客户主要有哪些特征，有什么产品可以给客户营销的。"
    print(f"\n用户问题: {user_query}")
    
    # 使用LLM自动规划并执行
    print("\n" + "=" * 80)
    print("LLM正在生成执行计划...")
    print("=" * 80)
    
    try:
        results = agent.run(
            user_query=user_query,
            use_llm=True
        )
        
        # 打印结果
        print("\n" + "=" * 80)
        print("执行结果摘要")
        print("=" * 80)
        
        if "final_answer" in results:
            print(f"\n最终答案: {results['final_answer']}")
        else:
            # 打印各步骤结果
            if "step1_output" in results:
                print(f"\n1. 到期客户: {results['step1_output']['count']}人")
            
            if "step2_output" in results:
                print(f"\n2. 客户特征:")
                profile = results['step2_output']
                print(f"   总金额: {profile['total_maturity_amount']:,.2f}")
            
            if "step3_output" in results:
                print(f"\n3. 推荐产品: {results['step3_output']['recommendation_count']}款")
            
            if "step4_output" in results:
                print(f"\n4. 营销策略已生成")
        
        # 保存结果
        output_file = "agent_result_llm.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"\n完整结果已保存到: {output_file}")
        
    except Exception as e:
        print(f"\n执行出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
