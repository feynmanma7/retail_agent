"""
理财清理智能待办、问答系统 Demo
支持调用小模型进行智能决策、客户信息查询、产品推荐等
"""
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, field


# =========================
# 1. 数据模型定义
# =========================

class Priority(Enum):
    """待办优先级"""
    HIGH = "高"
    MEDIUM = "中"
    LOW = "低"


class TodoStatus(Enum):
    """待办状态"""
    PENDING = "待处理"
    IN_PROGRESS = "处理中"
    COMPLETED = "已完成"
    CANCELLED = "已取消"


@dataclass
class TodoItem:
    """待办事项"""
    id: str
    title: str
    description: str
    priority: Priority
    status: TodoStatus = TodoStatus.PENDING
    customer_id: str = ""
    deadline: Optional[str] = None
    created_at: str = ""
    tags: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority.value,
            "status": self.status.value,
            "customer_id": self.customer_id,
            "deadline": self.deadline,
            "created_at": self.created_at,
            "tags": self.tags
        }


@dataclass
class Customer:
    """客户信息"""
    id: str
    name: str
    age: int
    phone: str
    risk_level: str  # R1-保守, R2-稳健, R3-平衡, R4-进取, R5-激进
    aum: float  # 资产规模
    products: List[Dict] = field(default_factory=list)
    preferences: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "phone": self.phone,
            "risk_level": self.risk_level,
            "aum": self.aum,
            "products": self.products,
            "preferences": self.preferences
        }


@dataclass
class Product:
    """产品信息"""
    id: str
    name: str
    type: str  # 固收类, 权益类, 混合类, 货币类
    min_amount: float
    expected_return: float  # 预期收益率
    duration: str  # 期限
    risk_level: str
    suitable_for: List[str] = field(default_factory=list)  # 适合的风险等级
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "min_amount": self.min_amount,
            "expected_return": self.expected_return,
            "duration": self.duration,
            "risk_level": self.risk_level,
            "suitable_for": self.suitable_for
        }


# =========================
# 2. 模拟数据库
# =========================

class MockDatabase:
    """模拟数据库"""
    
    def __init__(self):
        # 初始化客户数据
        self.customers = self._init_customers()
        
        # 初始化产品数据
        self.products = self._init_products()
        
        # 初始化待办事项
        self.todos = self._init_todos()
    
    def _init_customers(self) -> List[Customer]:
        """初始化客户数据"""
        return [
            Customer(
                id="C001",
                name="张三",
                age=45,
                phone="138****1234",
                risk_level="R3",
                aum=850000,
                products=[
                    {"name": "稳健理财A", "amount": 300000, "maturity_date": "2026-03-28"},
                    {"name": "货币基金B", "amount": 200000, "maturity_date": "2026-04-15"},
                ],
                preferences=["稳健型", "短期理财", "定期存款"]
            ),
            Customer(
                id="C002",
                name="李四",
                age=38,
                phone="139****5678",
                risk_level="R2",
                aum=450000,
                products=[
                    {"name": "一年期定存", "amount": 450000, "maturity_date": "2026-03-30"},
                ],
                preferences=["保守型", "定期存款", "稳健理财"]
            ),
            Customer(
                id="C003",
                name="王五",
                age=52,
                phone="136****3456",
                risk_level="R4",
                aum=1200000,
                products=[
                    {"name": "混合基金C", "amount": 500000, "maturity_date": "2026-04-01"},
                    {"name": "股票型基金D", "amount": 700000, "maturity_date": "2026-06-30"},
                ],
                preferences=["进取型", "长期投资", "基金定投"]
            ),
            Customer(
                id="C004",
                name="赵六",
                age=28,
                phone="137****9012",
                risk_level="R5",
                aum=250000,
                products=[
                    {"name": "短期理财E", "amount": 250000, "maturity_date": "2026-03-25"},
                ],
                preferences=["激进型", "短期投资", "新产品"]
            ),
        ]
    
    def _init_products(self) -> List[Product]:
        """初始化产品数据"""
        return [
            Product(
                id="P001",
                name="一年期稳健理财A",
                type="固收类",
                min_amount=50000,
                expected_return=0.032,
                duration="365天",
                risk_level="R2",
                suitable_for=["R1", "R2", "R3"]
            ),
            Product(
                id="P002",
                name="三年期优选理财B",
                type="固收类",
                min_amount=100000,
                expected_return=0.045,
                duration="1095天",
                risk_level="R2",
                suitable_for=["R2", "R3"]
            ),
            Product(
                id="P003",
                name="货币基金C",
                type="货币类",
                min_amount=1000,
                expected_return=0.018,
                duration="随时赎回",
                risk_level="R1",
                suitable_for=["R1", "R2", "R3", "R4", "R5"]
            ),
            Product(
                id="P004",
                name="平衡混合基金D",
                type="混合类",
                min_amount=100000,
                expected_return=0.055,
                duration="中长期",
                risk_level="R3",
                suitable_for=["R3", "R4"]
            ),
            Product(
                id="P005",
                name="进取股票基金E",
                type="权益类",
                min_amount=50000,
                expected_return=0.085,
                duration="长期持有",
                risk_level="R4",
                suitable_for=["R4", "R5"]
            ),
            Product(
                id="P006",
                name="新客专属理财F",
                type="固收类",
                min_amount=10000,
                expected_return=0.028,
                duration="90天",
                risk_level="R1",
                suitable_for=["R1", "R2"]
            ),
        ]
    
    def _init_todos(self) -> List[TodoItem]:
        """初始化待办事项"""
        today = datetime.now()
        
        return [
            TodoItem(
                id="T001",
                title="联系张三 - 理财产品到期提醒",
                description="张三的稳健理财A将于2026-03-28到期，金额30万，需提前联系推荐新产品",
                priority=Priority.HIGH,
                status=TodoStatus.PENDING,
                customer_id="C001",
                deadline=(today + timedelta(days=2)).strftime("%Y-%m-%d"),
                created_at=today.strftime("%Y-%m-%d"),
                tags=["到期提醒", "产品推荐", "高净值"]
            ),
            TodoItem(
                id="T002",
                title="李四 - 大额资金到期规划",
                description="李四的45万定存将于3月30日到期，客户偏好保守型产品",
                priority=Priority.HIGH,
                status=TodoStatus.IN_PROGRESS,
                customer_id="C002",
                deadline=(today + timedelta(days=3)).strftime("%Y-%m-%d"),
                created_at=today.strftime("%Y-%m-%d"),
                tags=["到期提醒", "大额客户", "保守型"]
            ),
            TodoItem(
                id="T003",
                title="王五 - 组合优化建议",
                description="王五持有120万资产，建议进行资产配置优化",
                priority=Priority.MEDIUM,
                status=TodoStatus.PENDING,
                customer_id="C003",
                deadline=(today + timedelta(days=7)).strftime("%Y-%m-%d"),
                created_at=today.strftime("%Y-%m-%d"),
                tags=["资产配置", "高净值", "组合优化"]
            ),
            TodoItem(
                id="T004",
                title="赵六 - 新产品推荐",
                description="赵六偏好新产品，可推荐新客专属理财F",
                priority=Priority.MEDIUM,
                status=TodoStatus.PENDING,
                customer_id="C004",
                deadline=(today + timedelta(days=5)).strftime("%Y-%m-%d"),
                created_at=today.strftime("%Y-%m-%d"),
                tags=["新产品推荐", "年轻客户"]
            ),
            TodoItem(
                id="T005",
                title="月度客户回访计划制定",
                description="制定4月份客户回访计划，重点关注高净值客户",
                priority=Priority.LOW,
                status=TodoStatus.PENDING,
                deadline=(today + timedelta(days=10)).strftime("%Y-%m-%d"),
                created_at=today.strftime("%Y-%m-%d"),
                tags=["回访计划", "月度任务"]
            ),
        ]
    
    # 查询方法
    def get_customer(self, customer_id: str) -> Optional[Customer]:
        """根据ID查询客户"""
        for customer in self.customers:
            if customer.id == customer_id:
                return customer
        return None
    
    def get_customer_by_name(self, name: str) -> Optional[Customer]:
        """根据姓名查询客户"""
        for customer in self.customers:
            if customer.name == name:
                return customer
        return None
    
    def get_all_customers(self) -> List[Customer]:
        """获取所有客户"""
        return self.customers
    
    def search_customers(self, keyword: str) -> List[Customer]:
        """搜索客户（姓名、电话）"""
        results = []
        keyword_lower = keyword.lower()
        for customer in self.customers:
            if (keyword_lower in customer.name.lower() or 
                keyword_lower in customer.phone.lower()):
                results.append(customer)
        return results
    
    def get_product(self, product_id: str) -> Optional[Product]:
        """根据ID查询产品"""
        for product in self.products:
            if product.id == product_id:
                return product
        return None
    
    def get_all_products(self) -> List[Product]:
        """获取所有产品"""
        return self.products
    
    def get_todos(self, status: Optional[TodoStatus] = None) -> List[TodoItem]:
        """获取待办事项"""
        if status:
            return [todo for todo in self.todos if todo.status == status]
        return self.todos
    
    def get_todo(self, todo_id: str) -> Optional[TodoItem]:
        """根据ID查询待办"""
        for todo in self.todos:
            if todo.id == todo_id:
                return todo
        return None
    
    def add_todo(self, todo: TodoItem) -> None:
        """添加待办事项"""
        self.todos.append(todo)
    
    def update_todo_status(self, todo_id: str, status: TodoStatus) -> bool:
        """更新待办状态"""
        for todo in self.todos:
            if todo.id == todo_id:
                todo.status = status
                return True
        return False


# =========================
# 3. 智能服务
# =========================

class LLMService:
    """LLM服务 - 支持多种LLM"""
    
    def __init__(self, provider: str = "ollama", model: str = "qwen3:0.6b"):
        self.provider = provider
        self.model = model
        self._init_client()
    
    def _init_client(self):
        """初始化LLM客户端"""
        if self.provider == "ollama":
            try:
                from ollama import chat
                self.client = chat
                print(f"✓ Ollama客户端初始化成功 (模型: {self.model})")
            except ImportError:
                print("⚠ 未安装ollama库，将使用模拟响应")
                self.client = None
        else:
            print(f"⚠ 不支持的provider: {self.provider}")
            self.client = None
    
    def chat(self, messages: List[Dict], system_prompt: str = "") -> str:
        """聊天接口"""
        if self.client is None:
            return self._mock_response(messages[-1].get("content", ""))
        
        full_messages = []
        if system_prompt:
            full_messages.append({"role": "system", "content": system_prompt})
        full_messages.extend(messages)
        
        try:
            response = self.client(
                model=self.model,
                messages=full_messages
            )
            return response.message.content
        except Exception as e:
            print(f"LLM调用失败: {e}")
            return self._mock_response(messages[-1].get("content", ""))
    
    def _mock_response(self, question: str) -> str:
        """模拟LLM响应（用于测试）"""
        return "这是一个模拟的响应。请安装Ollama以使用真实的大模型能力。"


class FinancialAssistant:
    """理财智能助手"""
    
    def __init__(self, db: MockDatabase, llm_service: LLMService):
        self.db = db
        self.llm = llm_service
    
    # =========================
    # 智能问答功能
    # =========================
    
    def answer_question(self, question: str) -> str:
        """智能问答"""
        # 构建系统提示
        system_prompt = """
你是一位专业的理财顾问助手，可以回答客户关于理财产品、投资建议、资产配置等问题。

回答时请注意：
1. 专业准确，避免误导
2. 根据客户风险等级给出建议
3. 语言简洁明了
4. 如果不确定，建议咨询专业理财经理
"""
        
        # 尝试从问题中提取实体
        if "客户" in question or "C001" in question:
            return self._handle_customer_question(question)
        elif "产品" in question or "P00" in question:
            return self._handle_product_question(question)
        else:
            # 通用问答
            response = self.llm.chat(
                messages=[{"role": "user", "content": question}],
                system_prompt=system_prompt
            )
            return response
    
    def _handle_customer_question(self, question: str) -> str:
        """处理客户相关问题"""
        # 提取客户ID或姓名
        customer = None
        for c in self.db.customers:
            if c.id in question or c.name in question:
                customer = c
                break
        
        if not customer:
            return "未找到相关客户信息，请提供客户ID或姓名"
        
        prompt = f"""
客户信息:
- 姓名: {customer.name}
- 年龄: {customer.age}
- 风险等级: {customer.risk_level}
- 资产规模: {customer.aum:,.0f}元
- 投资偏好: {', '.join(customer.preferences)}
- 持有产品: {len(customer.products)}个

问题: {question}
"""
        
        response = self.llm.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt="你是一位专业理财顾问，基于客户信息回答问题。"
        )
        
        return response
    
    def _handle_product_question(self, question: str) -> str:
        """处理产品相关问题"""
        if "推荐" in question:
            return self._generate_product_recommendation(question)
        
        # 列举产品
        products = self.db.get_all_products()
        product_list = "\n".join([
            f"{p.id}. {p.name} - {p.type}, 预期收益{p.expected_return*100:.1f}%, 风险{p.risk_level}"
            for p in products
        ])
        
        return f"可用产品列表:\n{product_list}"
    
    # =========================
    # 产品推荐功能
    # =========================
    
    def recommend_products(self, customer_id: str, top_k: int = 3) -> List[Dict]:
        """为客户推荐产品"""
        customer = self.db.get_customer(customer_id)
        if not customer:
            return []
        
        # 计算每个产品的匹配分数
        scored_products = []
        for product in self.db.get_all_products():
            score = self._calculate_match_score(customer, product)
            scored_products.append({
                "product": product,
                "score": score
            })
        
        # 排序并返回top_k
        scored_products.sort(key=lambda x: x["score"], reverse=True)
        
        recommendations = []
        for item in scored_products[:top_k]:
            product = item["product"]
            recommendations.append({
                "id": product.id,
                "name": product.name,
                "type": product.type,
                "expected_return": f"{product.expected_return*100:.1f}%",
                "duration": product.duration,
                "min_amount": f"{product.min_amount:,.0f}元",
                "match_reason": self._get_match_reason(customer, product),
                "score": item["score"]
            })
        
        return recommendations
    
    def _calculate_match_score(self, customer: Customer, product: Product) -> float:
        """计算客户与产品的匹配分数"""
        score = 0.0
        
        # 风险等级匹配
        if customer.risk_level in product.suitable_for:
            score += 40
        else:
            # 风险等级接近也给一定分数
            risk_levels = ["R1", "R2", "R3", "R4", "R5"]
            customer_idx = risk_levels.index(customer.risk_level)
            for suitable in product.suitable_for:
                suitable_idx = risk_levels.index(suitable)
                if abs(customer_idx - suitable_idx) <= 1:
                    score += 20
                    break
        
        # 金额匹配
        if customer.aum >= product.min_amount * 5:
            score += 20
        elif customer.aum >= product.min_amount:
            score += 10
        
        # 偏好匹配
        if product.type == "固收类" and "稳健型" in customer.preferences:
            score += 20
        elif product.type == "货币类" and "流动性" in customer.preferences:
            score += 20
        elif product.type == "权益类" and "进取型" in customer.preferences:
            score += 20
        elif product.type == "混合类" and "平衡型" in customer.preferences:
            score += 20
        
        # 新产品优惠
        if "新" in product.name and "新" in customer.preferences:
            score += 10
        
        return score
    
    def _get_match_reason(self, customer: Customer, product: Product) -> str:
        """获取推荐理由"""
        reasons = []
        
        if customer.risk_level in product.suitable_for:
            reasons.append(f"符合{customer.risk_level}风险等级")
        
        if customer.aum >= product.min_amount * 2:
            reasons.append(f"客户资金充足（{customer.aum:,.0f}元）")
        
        if product.type == "固收类" and "稳健" in customer.preferences:
            reasons.append("匹配稳健型偏好")
        
        if "新" in product.name:
            reasons.append("新产品优惠")
        
        return "; ".join(reasons) if reasons else "综合匹配"
    
    # =========================
    # 智能待办生成
    # =========================
    
    def generate_smart_todos(self) -> List[Dict]:
        """自动生成智能待办"""
        smart_todos = []
        today = datetime.now()
        
        # 1. 检测即将到期的产品
        for customer in self.db.customers:
            for product in customer.products:
                maturity_date = datetime.strptime(product["maturity_date"], "%Y-%m-%d")
                days_to_maturity = (maturity_date - today).days
                
                if 0 <= days_to_maturity <= 7:
                    priority = Priority.HIGH if days_to_maturity <= 3 else Priority.MEDIUM
                    
                    todo = {
                        "title": f"联系{customer.name} - {product['name']}到期提醒",
                        "description": f"客户{product['name']}将于{product['maturity_date']}到期，金额{product['amount']:,.0f}元，需提前联系推荐新产品",
                        "priority": priority.value,
                        "customer_id": customer.id,
                        "tags": ["到期提醒", "自动生成"],
                        "deadline": (today + timedelta(days=days_to_maturity-1)).strftime("%Y-%m-%d"),
                        "type": "maturity_reminder"
                    }
                    smart_todos.append(todo)
        
        # 2. 资产闲置提醒
        for customer in self.db.customers:
            # 假设如果客户AUM大于50万且没有短期产品，推荐活期理财
            if customer.aum >= 500000:
                has_liquid = any(p["name"] == "货币基金C" for p in customer.products)
                if not has_liquid:
                    todo = {
                        "title": f"{customer.name} - 闲置资金理财建议",
                        "description": f"客户资产{customer.aum:,.0f}元，建议配置流动性强的货币基金",
                        "priority": Priority.MEDIUM.value,
                        "customer_id": customer.id,
                        "tags": ["资产优化", "自动生成"],
                        "deadline": (today + timedelta(days=3)).strftime("%Y-%m-%d"),
                        "type": "asset_optimization"
                    }
                    smart_todos.append(todo)
        
        return smart_todos
    
    # =========================
    # 待办管理功能
    # =========================
    
    def get_todos(self, filters: Dict = None) -> List[Dict]:
        """获取待办列表，支持过滤"""
        todos = self.db.get_todos()
        result = [todo.to_dict() for todo in todos]
        
        if filters:
            # 按优先级过滤
            if "priority" in filters:
                result = [t for t in result if t["priority"] == filters["priority"]]
            
            # 按状态过滤
            if "status" in filters:
                result = [t for t in result if t["status"] == filters["status"]]
            
            # 按客户过滤
            if "customer_id" in filters:
                result = [t for t in result if t["customer_id"] == filters["customer_id"]]
        
        # 按优先级排序
        priority_order = {"高": 0, "中": 1, "低": 2}
        result.sort(key=lambda x: priority_order.get(x["priority"], 999))
        
        return result
    
    def create_todo(self, todo_data: Dict) -> Dict:
        """创建待办"""
        todo_id = f"T{len(self.db.todos) + 100:03d}"
        today = datetime.now().strftime("%Y-%m-%d")
        
        todo = TodoItem(
            id=todo_id,
            title=todo_data["title"],
            description=todo_data["description"],
            priority=Priority(todo_data.get("priority", "中")),
            status=TodoStatus(todo_data.get("status", "待处理")),
            customer_id=todo_data.get("customer_id", ""),
            deadline=todo_data.get("deadline", ""),
            created_at=today,
            tags=todo_data.get("tags", [])
        )
        
        self.db.add_todo(todo)
        return todo.to_dict()
    
    def complete_todo(self, todo_id: str) -> bool:
        """完成待办"""
        return self.db.update_todo_status(todo_id, TodoStatus.COMPLETED)
    
    def get_todo_details(self, todo_id: str) -> Optional[Dict]:
        """获取待办详情"""
        todo = self.db.get_todo(todo_id)
        if todo:
            details = todo.to_dict()
            
            # 如果有关联客户，添加客户信息
            if todo.customer_id:
                customer = self.db.get_customer(todo.customer_id)
                if customer:
                    details["customer"] = customer.to_dict()
                    
                    # 自动生成推荐产品
                    recommendations = self.recommend_products(customer.id, top_k=2)
                    details["recommendations"] = recommendations
            
            return details
        return None


# =========================
# 4. 交互式界面
# =========================

class FinancialTodoUI:
    """理财待办交互式界面"""
    
    def __init__(self, assistant: FinancialAssistant):
        self.assistant = assistant
        self.running = True
    
    def run(self):
        """运行交互式界面"""
        print("="*80)
        print("理财清理智能待办、问答系统")
        print("="*80)
        print()
        
        while self.running:
            self.show_menu()
            choice = input("请选择操作 (1-7, q退出): ").strip()
            
            if choice == "1":
                self.show_todos()
            elif choice == "2":
                self.create_todo()
            elif choice == "3":
                self.show_customer_info()
            elif choice == "4":
                self.show_products()
            elif choice == "5":
                self.recommend_products()
            elif choice == "6":
                self.ask_question()
            elif choice == "7":
                self.show_smart_todos()
            elif choice.lower() == "q":
                print("\n感谢使用，再见！")
                self.running = False
            else:
                print("\n无效选择，请重新输入")
            
            if self.running:
                input("\n按Enter键继续...")
    
    def show_menu(self):
        """显示菜单"""
        print("\n" + "="*80)
        print("主菜单")
        print("="*80)
        print("1. 查看待办事项")
        print("2. 创建待办事项")
        print("3. 查询客户信息")
        print("4. 查看产品列表")
        print("5. 产品推荐")
        print("6. 智能问答")
        print("7. 查看智能生成的待办")
        print("q. 退出")
        print("="*80)
    
    def show_todos(self):
        """显示待办事项"""
        print("\n--- 待办事项列表 ---")
        todos = self.assistant.get_todos()
        
        if not todos:
            print("暂无待办事项")
            return
        
        for todo in todos:
            print(f"\n[{todo['priority']}] {todo['id']}: {todo['title']}")
            print(f"  状态: {todo['status']}")
            print(f"  描述: {todo['description']}")
            if todo['deadline']:
                print(f"  截止: {todo['deadline']}")
            if todo['tags']:
                print(f"  标签: {', '.join(todo['tags'])}")
    
    def create_todo(self):
        """创建待办事项"""
        print("\n--- 创建待办事项 ---")
        
        title = input("标题: ").strip()
        description = input("描述: ").strip()
        priority = input("优先级 (高/中/低, 默认中): ").strip() or "中"
        
        todo_data = {
            "title": title,
            "description": description,
            "priority": priority
        }
        
        todo = self.assistant.create_todo(todo_data)
        print(f"\n✓ 待办已创建: {todo['id']}")
    
    def show_customer_info(self):
        """显示客户信息"""
        print("\n--- 查询客户信息 ---")
        keyword = input("请输入客户ID或姓名: ").strip()
        
        if keyword.startswith("C"):
            customer = self.assistant.db.get_customer(keyword)
        else:
            customer = self.assistant.db.get_customer_by_name(keyword)
        
        if not customer:
            print("未找到该客户")
            # 显示客户列表供选择
            print("\n可用客户:")
            for c in self.assistant.db.get_all_customers():
                print(f"  {c.id}: {c.name}")
            return
        
        print(f"\n客户信息:")
        print(f"  ID: {customer.id}")
        print(f"  姓名: {customer.name}")
        print(f"  年龄: {customer.age}")
        print(f"  风险等级: {customer.risk_level}")
        print(f"  资产规模: {customer.aum:,.0f}元")
        print(f"  投资偏好: {', '.join(customer.preferences)}")
        print(f"\n持有产品 ({len(customer.products)}个):")
        for p in customer.products:
            print(f"  - {p['name']}: {p['amount']:,.0f}元, 到期{p['maturity_date']}")
    
    def show_products(self):
        """显示产品列表"""
        print("\n--- 产品列表 ---")
        products = self.assistant.db.get_all_products()
        
        for product in products:
            print(f"\n{product.id}: {product.name}")
            print(f"  类型: {product.type}")
            print(f"  预期收益: {product.expected_return*100:.1f}%")
            print(f"  期限: {product.duration}")
            print(f"  最低金额: {product.min_amount:,.0f}元")
            print(f"  风险等级: {product.risk_level}")
            print(f"  适合: {', '.join(product.suitable_for)}")
    
    def recommend_products(self):
        """产品推荐"""
        print("\n--- 产品推荐 ---")
        customer_id = input("请输入客户ID: ").strip()
        
        recommendations = self.assistant.recommend_products(customer_id, top_k=3)
        
        if not recommendations:
            print("未找到该客户")
            return
        
        customer = self.assistant.db.get_customer(customer_id)
        print(f"\n为客户 {customer.name} 推荐的产品:")
        
        for i, rec in enumerate(recommendations, 1):
            print(f"\n{i}. {rec['name']}")
            print(f"   类型: {rec['type']}")
            print(f"   预期收益: {rec['expected_return']}")
            print(f"   期限: {rec['duration']}")
            print(f"   最低金额: {rec['min_amount']}")
            print(f"   匹配理由: {rec['match_reason']}")
            print(f"   匹配分数: {rec['score']}")
    
    def ask_question(self):
        """智能问答"""
        print("\n--- 智能问答 ---")
        print("你可以咨询:")
        print("  - 客户信息相关问题")
        print("  - 产品相关问题")
        print("  - 投资建议")
        print("  - 资产配置")
        
        question = input("\n请输入你的问题: ").strip()
        
        if not question:
            print("问题不能为空")
            return
        
        print("\n回答:")
        print(self.assistant.answer_question(question))
    
    def show_smart_todos(self):
        """显示智能生成的待办"""
        print("\n--- 智能生成的待办 ---")
        smart_todos = self.assistant.generate_smart_todos()
        
        if not smart_todos:
            print("当前没有需要处理的智能待办")
            return
        
        print(f"系统自动识别了 {len(smart_todos)} 个待办事项:\n")
        
        for i, todo in enumerate(smart_todos, 1):
            print(f"{i}. [{todo['priority']}] {todo['title']}")
            print(f"   描述: {todo['description']}")
            print(f"   截止: {todo['deadline']}")
            print(f"   类型: {todo['type']}")
            print()


# =========================
# 5. 主程序
# =========================

def main():
    """主函数"""
    print("\n正在初始化系统...")
    
    # 初始化数据库
    db = MockDatabase()
    print(f"✓ 数据库初始化完成")
    print(f"  - 客户数: {len(db.customers)}")
    print(f"  - 产品数: {len(db.products)}")
    print(f"  - 待办数: {len(db.todos)}")
    
    # 初始化LLM服务
    llm_service = LLMService(provider="ollama", model="qwen3:0.6b")
    
    # 初始化智能助手
    assistant = FinancialAssistant(db, llm_service)
    print("✓ 智能助手初始化完成")
    
    # 启动交互式界面
    ui = FinancialTodoUI(assistant)
    ui.run()


if __name__ == "__main__":
    main()
