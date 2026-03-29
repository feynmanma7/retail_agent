# 理财清理智能待办、问答系统 Demo

一个支持调用小模型的智能理财待办管理系统，具备客户信息查询、产品推荐、智能问答等功能。

## 功能特性

### 核心功能
- ✅ **客户管理** - 客户信息查询、搜索、资产管理
- ✅ **产品管理** - 产品列表查询、详情查看
- ✅ **智能推荐** - 基于客户风险等级和偏好的产品推荐
- ✅ **待办管理** - 创建、查看、完成待办事项
- ✅ **智能生成** - 自动检测到期产品、资产闲置，生成智能待办
- ✅ **智能问答** - 支持客户、产品、投资建议等问答
- ✅ **LLM集成** - 支持Ollama本地小模型调用

### 技术特点
- 🚀 纯Python实现，零外部框架依赖
- 📦 模块化设计，易于扩展
- 🔄 支持交互式CLI和RESTful API两种模式
- 🤖 集成Ollama本地LLM，支持智能决策
- 💾 内置模拟数据库，开箱即用

## 快速开始

### 方式1: 交互式CLI模式

```bash
# 直接运行
python run_financial_todos.py

# 或运行主程序
python financial_todos.py
```

### 方式2: API服务模式

```bash
# 1. 安装API依赖
pip install -r requirements_api.txt

# 2. 启动API服务
python financial_todos_api.py

# 服务将在 http://localhost:5000 启动
```

## 使用说明

### CLI模式

启动后会看到交互式菜单：

```
============================================================
主菜单
============================================================
1. 查看待办事项
2. 创建待办事项
3. 查询客户信息
4. 查看产品列表
5. 产品推荐
6. 智能问答
7. 查看智能生成的待办
q. 退出
============================================================
```

#### 功能1: 查看待办事项
显示所有待办事项，按优先级排序，包含状态、描述、截止日期等信息。

#### 功能2: 创建待办事项
手动创建新的待办事项，可设置标题、描述、优先级。

#### 功能3: 查询客户信息
- 输入客户ID（如 C001）或姓名（如 张三）
- 查看客户详细信息：年龄、风险等级、资产规模、投资偏好
- 查看客户持有产品及到期情况

#### 功能4: 查看产品列表
展示所有可用产品，包括：
- 产品类型（固收类、权益类、混合类、货币类）
- 预期收益率
- 投资期限
- 最低投资金额
- 适合的风险等级

#### 功能5: 产品推荐
输入客户ID，系统自动推荐最匹配的3个产品，包括：
- 匹配理由
- 匹配分数
- 产品详细信息

#### 功能6: 智能问答
可以咨询以下类型问题：
- 客户信息：`张三的风险等级是多少？`
- 产品信息：`有哪些稳健型产品？`
- 投资建议：`R3等级的客户适合什么产品？`
- 资产配置：`120万资产如何配置？`

#### 功能7: 查看智能生成的待办
系统自动检测：
- 即将到期的产品（7天内）
- 资产闲置情况
- 生成相应的待办提醒

### API模式

#### 健康检查
```bash
curl http://localhost:5000/api/health
```

#### 获取所有客户
```bash
curl http://localhost:5000/api/customers
```

#### 获取单个客户
```bash
curl http://localhost:5000/api/customers/C001
```

#### 搜索客户
```bash
curl http://localhost:5000/api/customers/search?keyword=张三
```

#### 获取产品列表
```bash
curl http://localhost:5000/api/products
```

#### 产品推荐
```bash
curl http://localhost:5000/api/recommendations?customer_id=C001&top_k=3
```

#### 获取待办列表
```bash
# 所有待办
curl http://localhost:5000/api/todos

# 按状态过滤
curl http://localhost:5000/api/todos?status=待处理

# 按优先级过滤
curl http://localhost:5000/api/todos?priority=高

# 按客户过滤
curl http://localhost:5000/api/todos?customer_id=C001
```

#### 获取待办详情
```bash
curl http://localhost:5000/api/todos/T001
```

#### 创建待办
```bash
curl -X POST http://localhost:5000/api/todos \
  -H "Content-Type: application/json" \
  -d '{
    "title": "联系客户张三",
    "description": "理财产品到期提醒",
    "priority": "高"
  }'
```

#### 完成待办
```bash
curl -X PUT http://localhost:5000/api/todos/T001/complete
```

#### 获取智能待办
```bash
curl http://localhost:5000/api/smart-todos
```

#### 智能问答
```bash
curl -X POST http://localhost:5000/api/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "张三适合什么风险等级的产品？"
  }'
```

#### 获取统计信息
```bash
curl http://localhost:5000/api/statistics
```

## 数据模型

### 客户信息
```json
{
  "id": "C001",
  "name": "张三",
  "age": 45,
  "phone": "138****1234",
  "risk_level": "R3",
  "aum": 850000,
  "products": [...],
  "preferences": ["稳健型", "短期理财"]
}
```

### 产品信息
```json
{
  "id": "P001",
  "name": "一年期稳健理财A",
  "type": "固收类",
  "min_amount": 50000,
  "expected_return": 0.032,
  "duration": "365天",
  "risk_level": "R2",
  "suitable_for": ["R1", "R2", "R3"]
}
```

### 待办事项
```json
{
  "id": "T001",
  "title": "联系张三 - 理财产品到期提醒",
  "description": "张三的稳健理财A将于2026-03-28到期",
  "priority": "高",
  "status": "待处理",
  "customer_id": "C001",
  "deadline": "2026-03-26",
  "tags": ["到期提醒", "产品推荐"]
}
```

## 产品推荐算法

系统根据以下因素计算客户与产品的匹配分数：

1. **风险等级匹配** (40分) - 完全匹配得满分，接近得部分分数
2. **金额匹配** (20分) - 资产充足度
3. **偏好匹配** (20分) - 产品类型与客户偏好一致
4. **新产品优惠** (10分) - 新产品匹配新客户偏好
5. **总分** (最高100分) - 综合评估推荐优先级

## LLM集成

系统支持通过Ollama调用本地小模型：

### 安装Ollama
```bash
# 访问 https://ollama.ai/download 下载安装

# 拉取模型
ollama pull qwen3:0.6b

# 测试
ollama run qwen3:0.6b
```

### 配置模型
在 `FinancialAssistant` 类中可以修改模型：
```python
llm_service = LLMService(provider="ollama", model="qwen3:0.6b")
```

支持的其他模型：
- `qwen3:0.6b` - 通义千问 0.6B（轻量，适合本地）
- `deepseek-r1:1.5b` - DeepSeek R1 1.5B
- `phi3` - Microsoft Phi-3
- 其他Ollama支持的模型

## 扩展开发

### 添加新的数据

#### 添加客户
```python
from financial_todos import Customer, Priority

new_customer = Customer(
    id="C005",
    name="新客户",
    age=35,
    phone="138****0000",
    risk_level="R2",
    aum=300000,
    preferences=["稳健型"]
)
db.customers.append(new_customer)
```

#### 添加产品
```python
from financial_todos import Product

new_product = Product(
    id="P007",
    name="新产品",
    type="固收类",
    min_amount=10000,
    expected_return=0.025,
    duration="180天",
    risk_level="R2",
    suitable_for=["R2", "R3"]
)
db.products.append(new_product)
```

### 自定义推荐算法

修改 `FinancialAssistant._calculate_match_score()` 方法：
```python
def _calculate_match_score(self, customer: Customer, product: Product) -> float:
    # 实现你的推荐逻辑
    score = 0.0
    # ... 你的计算逻辑
    return score
```

### 添加新的智能待办规则

修改 `FinancialAssistant.generate_smart_todos()` 方法：
```python
def generate_smart_todos(self) -> List[Dict]:
    smart_todos = []
    # ... 添加你的规则
    return smart_todos
```

## 项目结构

```
retail_agent/
├── financial_todos.py           # 核心业务逻辑
├── financial_todos_api.py       # API服务
├── run_financial_todos.py       # CLI快速启动
├── requirements_api.txt          # API依赖
└── FinancialTodos_README.md     # 本文档
```

## 测试数据

系统内置了4个客户、6个产品、5个待办事项的测试数据，可以直接运行体验。

### 客户列表
- C001: 张三 - R3等级, 85万资产
- C002: 李四 - R2等级, 45万资产
- C003: 王五 - R4等级, 120万资产
- C004: 赵六 - R5等级, 25万资产

### 产品列表
- P001: 一年期稳健理财A - 3.2%收益
- P002: 三年期优选理财B - 4.5%收益
- P003: 货币基金C - 1.8%收益
- P004: 平衡混合基金D - 5.5%收益
- P005: 进取股票基金E - 8.5%收益
- P006: 新客专属理财F - 2.8%收益

## 注意事项

1. **Ollama服务**: 确保Ollama服务已启动且模型已下载
2. **内存占用**: 小模型占用内存较少，可在普通笔记本运行
3. **数据持久化**: 当前使用内存存储，重启后数据重置
4. **API服务**: 默认端口5000，可在代码中修改

## 常见问题

### Q: Ollama调用失败怎么办？
A: 检查Ollama服务是否启动，模型是否已下载，或使用模拟模式运行。

### Q: 如何连接真实数据库？
A: 替换 `MockDatabase` 类，实现真实的数据库连接。

### Q: 支持哪些LLM模型？
A: 支持Ollama的所有模型，建议使用小模型以降低资源占用。

### Q: API如何部署到生产环境？
A: 使用 gunicorn 或 uWSGI 等 WSGI 服务器部署。

## 许可

MIT License
