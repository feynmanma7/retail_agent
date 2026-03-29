"""
LangGraph + Ollama 示例
演示如何使用LangGraph框架调用Ollama本地模型
"""
import json
from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_ollama import ChatOllama


# =========================
# 1. 定义State类型
# =========================

class AgentState(TypedDict):
    """Agent状态定义"""
    messages: Annotated[Sequence, add_messages]
    step_count: int
    tools_used: list
    results: dict


# =========================
# 2. 定义工具函数
# =========================

def get_maturing_customers(days: int) -> list:
    """查询未来N天内到期的客户"""
    print(f"[Tool] 查询未来{days}天到期客户")
    # 模拟数据
    customers = [
        {"id": "C001", "name": "张三", "maturing_date": "2026-03-28", "amount": 500000},
        {"id": "C002", "name": "李四", "maturing_date": "2026-03-30", "amount": 300000},
        {"id": "C003", "name": "王五", "maturing_date": "2026-04-01", "amount": 800000},
    ]
    return customers


def analyze_customer_profile(customer_list: list) -> dict:
    """分析客户群体特征"""
    print(f"[Tool] 分析客户特征: {len(customer_list)}个客户")
    profile = {
        "total_customers": len(customer_list),
        "avg_amount": sum(c["amount"] for c in customer_list) / len(customer_list),
        "risk_level": "R3",
        "main_age_group": "35-50",
        "product_preferences": ["稳健型", "短期理财"]
    }
    return profile


def recommend_products(customer_features: dict) -> list:
    """基于客户特征推荐产品"""
    print(f"[Tool] 推荐产品: {customer_features}")
    products = [
        {"name": "一年期稳健理财A", "type": "固定收益", "min_amount": 100000},
        {"name": "三年期优选理财B", "type": "固定收益", "min_amount": 500000},
        {"name": "货币基金C", "type": "流动性", "min_amount": 10000},
    ]
    return products


def generate_marketing_strategy(customer_features: dict, products: list) -> dict:
    """生成营销策略"""
    print("[Tool] 生成营销策略")
    strategy = {
        "target_segment": customer_features["main_age_group"] + "岁客户",
        "key_message": "稳健理财，财富增值",
        "recommended_products": [p["name"] for p in products[:2]],
        "approach": "主动电话营销 + 短信提醒"
    }
    return strategy


# 工具注册表
TOOL_REGISTRY = {
    "get_maturing_customers": get_maturing_customers,
    "analyze_customer_profile": analyze_customer_profile,
    "recommend_products": recommend_products,
    "generate_marketing_strategy": generate_marketing_strategy,
}


# =========================
# 3. 定义LangGraph节点
# =========================

def llm_node(state: AgentState) -> AgentState:
    """LLM决策节点 - 决定下一步使用哪个工具"""
    print("\n" + "="*60)
    print("LLM决策节点: 分析当前状态，决定下一步行动")
    print("="*60)
    
    # 初始化Ollama客户端
    llm = ChatOllama(
        model="qwen3:0.6b",
        temperature=0
    )
    
    # 构建system prompt
    tools_info = json.dumps(list(TOOL_REGISTRY.keys()), ensure_ascii=False)
    system_prompt = f"""
你是金融投顾Agent的决策中枢。
当前可用工具: {tools_info}

根据对话上下文，如果需要调用工具，请按照以下JSON格式输出:
{{
  "action": "tool_call",
  "tool": "工具名称",
  "arguments": {{参数}}
}}

如果可以直接回答，输出:
{{
  "action": "answer",
  "message": "你的回答"
}}
"""
    
    # 构建消息列表
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(state["messages"])
    
    try:
        # 调用Ollama
        response = llm.invoke(messages)
        response_content = response.content
        
        print(f"LLM响应: {response_content}")
        
        # 解析LLM响应
        import re
        match = re.search(r'\{.*\}', response_content, re.DOTALL)
        if match:
            decision = json.loads(match.group(0))
            state["llm_decision"] = decision
        else:
            # 无法解析，默认回答
            state["llm_decision"] = {
                "action": "answer",
                "message": response_content
            }
    except Exception as e:
        print(f"LLM调用失败: {e}")
        state["llm_decision"] = {
            "action": "answer",
            "message": "抱歉，处理过程中出现错误。"
        }
    
    return state


def tool_node(state: AgentState) -> AgentState:
    """工具执行节点"""
    print("\n" + "="*60)
    print("工具执行节点: 执行LLM指定的工具")
    print("="*60)
    
    decision = state.get("llm_decision", {})
    
    if decision.get("action") != "tool_call":
        print("无需执行工具")
        return state
    
    tool_name = decision.get("tool")
    arguments = decision.get("arguments", {})
    
    print(f"执行工具: {tool_name}")
    print(f"参数: {arguments}")
    
    # 查找并执行工具
    tool_func = TOOL_REGISTRY.get(tool_name)
    if not tool_func:
        error_msg = f"未找到工具: {tool_name}"
        print(error_msg)
        result = {"error": error_msg}
    else:
        try:
            result = tool_func(**arguments)
            print(f"✓ 工具执行成功: {type(result)}")
        except Exception as e:
            error_msg = f"工具执行失败: {e}"
            print(error_msg)
            result = {"error": error_msg}
    
    # 保存结果
    state["step_count"] += 1
    state["tools_used"].append(tool_name)
    state["results"][f"step_{state['step_count']}_{tool_name}"] = result
    
    # 添加工具结果到消息历史
    result_message = f"工具 {tool_name} 执行完成，结果: {json.dumps(result, ensure_ascii=False, default=str)}"
    state["messages"].append({"role": "tool", "content": result_message})
    
    return state


def should_continue(state: AgentState) -> str:
    """条件边：决定是否继续执行"""
    decision = state.get("llm_decision", {})
    
    # 如果LLM决定回答，则结束
    if decision.get("action") == "answer":
        return "answer"
    
    # 如果执行了4步，强制结束
    if state["step_count"] >= 4:
        return "answer"
    
    # 否则继续
    return "continue"


def answer_node(state: AgentState) -> AgentState:
    """最终回答节点"""
    print("\n" + "="*60)
    print("最终回答节点: 生成最终响应")
    print("="*60)
    
    # 如果LLM直接回答，使用LLM的回答
    if state.get("llm_decision", {}).get("action") == "answer":
        final_answer = state["llm_decision"]["message"]
    else:
        # 基于所有工具结果生成总结
        llm = ChatOllama(model="qwen3:0.6b", temperature=0)
        
        summary_prompt = f"""
基于以下工具执行结果，为用户生成一个友好的总结回复:

工具执行历史:
{json.dumps(state['results'], ensure_ascii=False, indent=2, default=str)}

请用友好的语言总结以上结果。
"""
        
        try:
            response = llm.invoke([{"role": "user", "content": summary_prompt}])
            final_answer = response.content
        except:
            final_answer = "分析完成，请查看详细结果。"
    
    state["final_answer"] = final_answer
    state["messages"].append({"role": "assistant", "content": final_answer})
    
    print(f"\n最终答案:\n{final_answer}")
    
    return state


# =========================
# 4. 构建LangGraph
# =========================

def create_agent_graph() -> StateGraph:
    """创建Agent图"""
    
    # 创建图
    graph = StateGraph(AgentState)
    
    # 添加节点
    graph.add_node("llm_node", llm_node)
    graph.add_node("tool_node", tool_node)
    graph.add_node("answer_node", answer_node)
    
    # 添加边
    graph.add_edge(START, "llm_node")
    graph.add_conditional_edges(
        "llm_node",
        should_continue,
        {
            "continue": "tool_node",
            "answer": "answer_node"
        }
    )
    graph.add_edge("tool_node", "llm_node")
    graph.add_edge("answer_node", END)
    
    return graph


# =========================
# 5. 运行示例
# =========================

def main():
    """主函数"""
    print("="*80)
    print("LangGraph + Ollama Agent 示例")
    print("="*80)
    
    # 创建并编译图
    graph = create_agent_graph()
    compiled_graph = graph.compile()
    
    # 可选：打印图结构
    print("\n图结构:")
    print(compiled_graph.get_graph().print_ascii())
    
    # 初始化状态
    initial_state: AgentState = {
        "messages": [
            {"role": "user", "content": "请帮我查询一周内有理财产品到期的客户，分析客户特征，推荐合适的产品。"}
        ],
        "step_count": 0,
        "tools_used": [],
        "results": {}
    }
    
    print("\n初始状态:")
    print(json.dumps(initial_state, ensure_ascii=False, indent=2))
    
    # 执行图
    print("\n" + "#"*80)
    print("开始执行Agent...")
    print("#"*80 + "\n")
    
    final_state = compiled_graph.invoke(initial_state)
    
    # 输出结果
    print("\n" + "#"*80)
    print("执行完成")
    print("#"*80)
    
    print(f"\n执行的步骤数: {final_state['step_count']}")
    print(f"使用的工具: {final_state['tools_used']}")
    print(f"\n最终结果:")
    print(json.dumps(final_state.get('results', {}), ensure_ascii=False, indent=2, default=str))
    
    # 保存结果
    with open("langgraph_result.json", "w", encoding="utf-8") as f:
        json.dump(final_state, f, ensure_ascii=False, indent=2, default=str)
    print("\n结果已保存到: langgraph_result.json")


# =========================
# 6. 简化版示例（更直观）
# =========================

def simple_example():
    """简化版示例：直接使用LangGraph的线性流程"""
    print("\n" + "="*80)
    print("简化版示例：固定流程")
    print("="*80)
    
    class SimpleState(TypedDict):
        text: str
        step_results: dict
    
    def step1_query_customers(state: SimpleState) -> SimpleState:
        """步骤1: 查询到期客户"""
        customers = get_maturing_customers(7)
        state["step_results"]["customers"] = customers
        state["text"] += f"\n步骤1: 查询到{len(customers)}个到期客户"
        return state
    
    def step2_analyze_profile(state: SimpleState) -> SimpleState:
        """步骤2: 分析客户特征"""
        profile = analyze_customer_profile(state["step_results"]["customers"])
        state["step_results"]["profile"] = profile
        state["text"] += f"\n步骤2: 分析完成，平均资产{profile['avg_amount']:.0f}"
        return state
    
    def step3_recommend_products(state: SimpleState) -> SimpleState:
        """步骤3: 推荐产品"""
        products = recommend_products(state["step_results"]["profile"])
        state["step_results"]["products"] = products
        state["text"] += f"\n步骤3: 推荐了{len(products)}个产品"
        return state
    
    def step4_generate_strategy(state: SimpleState) -> SimpleState:
        """步骤4: 生成营销策略"""
        strategy = generate_marketing_strategy(
            state["step_results"]["profile"],
            state["step_results"]["products"]
        )
        state["step_results"]["strategy"] = strategy
        state["text"] += f"\n步骤4: 生成营销策略: {strategy['key_message']}"
        return state
    
    # 构建简单线性图
    simple_graph = StateGraph(SimpleState)
    simple_graph.add_node("query", step1_query_customers)
    simple_graph.add_node("analyze", step2_analyze_profile)
    simple_graph.add_node("recommend", step3_recommend_products)
    simple_graph.add_node("strategy", step4_generate_strategy)
    
    simple_graph.add_edge(START, "query")
    simple_graph.add_edge("query", "analyze")
    simple_graph.add_edge("analyze", "recommend")
    simple_graph.add_edge("recommend", "strategy")
    simple_graph.add_edge("strategy", END)
    
    # 执行
    compiled = simple_graph.compile()
    initial_state = {
        "text": "开始处理",
        "step_results": {}
    }
    
    result = compiled.invoke(initial_state)
    
    print("\n执行结果:")
    print(result["text"])
    print("\n详细数据:")
    print(json.dumps(result["step_results"], ensure_ascii=False, indent=2))
    
    return result


if __name__ == "__main__":
    # 运行完整示例
    main()
    
    print("\n\n" + "="*80)
    print("运行简化版示例...")
    print("="*80 + "\n")
    
    # 运行简化示例
    simple_example()
