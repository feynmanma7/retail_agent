"""
Agent使用示例 - 手动规划模式
不使用LLM，直接指定执行计划
"""
import json
from agent_core import create_agent


def main():
    """主函数 - 演示手动规划模式"""
    print("=" * 80)
    print("Agent 示例 - 理财产品到期客户推荐")
    print("=" * 80)
    
    # 创建Agent实例
    agent = create_agent(skill_dir="skills")
    
    # 打印已加载的skills
    print("\n已加载的Skills:")
    print(json.dumps(agent.skill_loader.list_skills(), 
                    indent=2, ensure_ascii=False))
    
    # 用户问题
    user_query = "请帮我查询一周内有理财产品到期的客户，看客户主要有哪些特征，有什么产品可以给客户营销的。"
    print(f"\n用户问题: {user_query}")
    
    # 手动指定执行计划（不使用LLM）
    manual_plan = [
        {
            "step": 1,
            "tool": "query_maturing_customers",
            "arguments": {"days": 7}
        },
        {
            "step": 2,
            "tool": "analyze_customer_profile",
            "arguments": {"customer_list": "step1_output"}
        },
        {
            "step": 3,
            "tool": "recommend_products",
            "arguments": {"customer_features": "step2_output"}
        },
        {
            "step": 4,
            "tool": "generate_marketing_strategy",
            "arguments": {
                "customer_features": "step2_output",
                "recommended_products": "step3_output"
            }
        }
    ]
    
    # 执行Agent
    print("\n" + "=" * 80)
    print("开始执行Agent")
    print("=" * 80)
    
    try:
        results = agent.run(
            user_query=user_query,
            use_llm=False,
            manual_plan=manual_plan
        )
        
        print("\n" + "=" * 80)
        print("执行结果摘要")
        print("=" * 80)
        
        # 打印关键结果
        if "step1_output" in results:
            print(f"\n1. 到期客户数量: {results['step1_output']['count']}")
        
        if "step2_output" in results:
            print(f"\n2. 客户特征:")
            profile = results['step2_output']
            print(f"   - 总金额: {profile['total_maturity_amount']:,.2f}")
            print(f"   - 平均金额: {profile['avg_maturity_amount']:,.2f}")
            print(f"   - 高/中/低资产客户: {profile['amount_distribution']}")
        
        if "step3_output" in results:
            print(f"\n3. 推荐产品:")
            recs = results['step3_output']
            print(f"   - 客户分群: {recs['customer_segment']}")
            print(f"   - 推荐产品数: {recs['recommendation_count']}")
            for i, p in enumerate(recs['products'], 1):
                print(f"   {i}. {p['name']} - {p['expected_return']} ({p['risk_level']})")
        
        if "step4_output" in results:
            print(f"\n4. 营销策略:")
            strategy = results['step4_output']
            print(f"   - 整体策略: {strategy['overall_strategy']}")
            print(f"   - 优先级: {strategy['priority']}")
            print(f"   - 预期转化: {strategy['expected_outcomes']}")
        
        # 打印执行历史
        print("\n" + "=" * 80)
        print("执行历史")
        print("=" * 80)
        history = agent.memory.get_history()
        for item in history:
            print(f"\n步骤: {item['step']}")
            print(f"工具: {item['tool']}")
            print(f"输入: {item['input']}")
            print(f"输出: {item['output']}")
        
        # 保存完整结果到文件
        output_file = "agent_result_manual.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"\n完整结果已保存到: {output_file}")
        
    except Exception as e:
        print(f"\n执行出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
