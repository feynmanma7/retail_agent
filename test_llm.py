from ollama import chat

import json

# =========================
# 1️⃣ 模拟工具函数（你可以替换成真实SQL/模型调用）
# =========================

def get_maturing_customers(days):
    print(f"[Tool] 查询未来{days}天到期客户")
    # 模拟返回客户列表
    return ["C001", "C002", "C003"]

def analyze_customer_profile(customer_list):
    print(f"[Tool] 分析客户特征: {customer_list}")
    # 模拟返回特征
    return {
        "avg_aum": 120000,
        "risk_level": "R3",
        "main_age_group": "35-50"
    }

def recommend_products(customer_features):
    print(f"[Tool] 推荐产品: {customer_features}")
    return ["一年期封闭理财A", "三年期封闭理财B"]

def generate_marketing_strategy(customer_features, recommended_products):
    print("[Tool] 生成营销策略")
    return {
        "strategy": "重点推荐稳健型封闭理财产品",
        "products": recommended_products
    }

# =========================
# 2️⃣ 注册工具
# =========================

TOOL_REGISTRY = {
    "get_maturing_customers": get_maturing_customers,
    "analyze_customer_profile": analyze_customer_profile,
    "recommend_products": recommend_products,
    "generate_marketing_strategy": generate_marketing_strategy
}

# =========================
# 3️⃣ 解析模型输出
# =========================

def execute_plan(llm_output_json: str):
    data = json.loads(llm_output_json)

    if "plan" not in data:
        print("无执行计划")
        return data.get("final_answer")

    memory = {}  # 用于存储每一步输出

    for step in data["plan"]:
        step_id = step["step"]
        tool_name = step["tool"]
        arguments = step.get("arguments", {})

        # 🔹 解析参数中的 stepX_output
        parsed_args = {}
        for k, v in arguments.items():
            if isinstance(v, str) and v.startswith("step"):
                parsed_args[k] = memory.get(v)
            else:
                parsed_args[k] = v

        print(f"\n=== 执行 Step {step_id}: {tool_name} ===")

        tool_func = TOOL_REGISTRY.get(tool_name)
        if not tool_func:
            raise ValueError(f"未注册的工具: {tool_name}")

        result = tool_func(**parsed_args)

        # 保存结果
        memory[f"step{step_id}_output"] = result

    print("\n=== 执行完成 ===")
    return memory


# =========================
# 4️⃣ 测试
# =========================

llm_output = """
{
  "plan": [
    {
      "step": 1,
      "tool": "get_maturing_customers",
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
}
"""


"""
response = chat(
    model='qwen3:0.6b',
    messages=[{'role': 'user', 'content': '什么是agent!'}],
)
print(response.message.content)

print('deepseek', '*' * 20)

response = chat(
    model='deepseek-r1:1.5b',
    messages=[{'role': 'user', 'content': '什么是agent!!'}],
)
print(response.message.content)
"""


# Build an agent from scratch without framework
# 请帮我设计一个agent，不引用第三方库
# 能够实现回答：请帮我查询一周内有理财产品到期的客户，看客户主要有哪些特征，有什么产品可以给客户营销的。
# 也编写一些自定义的函数或者tool、skill等，供上面的deepseek大模型来决策或者plan

def query_clients_with_expiring_products():
    # 查询一周内有理财产品到期的客户
    pass

def analyze_client_features(client_data):
    # 分析客户主要特征
    pass

def recommend_marketing_products(client_data):
    # 推荐营销产品
    pass

# 自定义工具函数
def get_client_data(client_id):
    # 根据客户ID获取客户数据
    return {"id": client_id, "name": "客户A", "age": 30}

def get_product_recommendations(client_data):
    # 根据客户数据获取产品推荐
    return {"product": "理财产品A", "type": "定期存款"}

import json
import re

def extract_json(text):
    # 提取第一个 { ... } 结构
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("未找到JSON结构")

    json_str = match.group(0)

    # 替换单引号为双引号（防止模型乱用）
    json_str = json_str.replace("'", '"')

    # 去掉尾逗号
    json_str = re.sub(r",\s*}", "}", json_str)
    json_str = re.sub(r",\s*]", "]", json_str)

    return json.loads(json_str)


# agent流程代码
def agent_process(user_prompt="请帮我查询一周内有理财产品到期的客户，看客户主要有哪些特征，有什么产品可以给客户营销的。"):
    # 补充大模型调用进行决策或者规划内容，
    # 最终完成"请帮我查询一周内有理财产品到期的客户，看客户主要有哪些特征，有什么产品可以给客户营销的。"
    # 1. 大模型从众多tool或者skill里选择，查询一周内有理财产品到期的客户
    # 2. 大模型决定对每个到期客户，调用analyze_client_features函数分析客户主要特征
    # 3. 大模型决定对每个到期客户，调用recommend_marketing_products函数推荐营销产品
    # 请完成代码编写，体现大模型的决策（第一步，由大模型来选择调用查询产品到期的客户函数）

    system_prompt = """
        你是企业内部智能投顾分析Agent的决策中枢。

        你的职责：
        1. 根据用户问题判断是否需要调用工具。
        2. 如果需要调用工具，必须输出严格JSON格式的执行计划。
        3. 不允许输出任何解释性文字。
        4. 不允许输出Markdown。
        5. 只能输出JSON，去掉json标识字符，字符串一定要有引号，要符合json格式，确保生成的字符串可以直接用json.loads加载，

        当前可用工具如下：

        1. get_maturing_customers
        功能：查询未来N天内理财产品到期客户
        参数：
            days: int

        2. analyze_customer_profile
        功能：分析客户群体特征（资产规模、风险等级、年龄段、持仓结构等）
        参数：
            customer_list: list

        3. recommend_products
        功能：基于客户特征生成推荐产品清单
        参数：
            customer_features: object

        4. generate_marketing_strategy
        功能：生成营销策略建议
        参数：
            customer_features: object
            recommended_products: list

        如果需要调用工具，必须输出如下结构：

        {
        "plan": [
            {
            "step": 1,
            "tool": "工具名称",
            "arguments": {参数}
            }
        ]
        }

        如果问题可以直接回答，不需要调用工具，则输出：

        {
        "final_answer": "你的回答"
        }
    """
        
    prompt = system_prompt + user_prompt

    response = chat(
        #model='deepseek-r1:1.5b',
        model='qwen3:0.6b',
        messages=[{'role': 'user', 'content': prompt}],
    )
    print('response', response)

    resp = response.message.content
    print('resp')
    print(resp)
    print('-' * 20, '\n')

    memory_result = execute_plan(resp)

    print("\n最终Memory结果：")
    print(memory_result)



# 测试agent
agent_process()
