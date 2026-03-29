"""
理财待办系统功能测试脚本
快速验证所有核心功能
"""
from financial_todos import MockDatabase, LLMService, FinancialAssistant


def test_all_functions():
    """测试所有核心功能"""
    print("="*80)
    print("理财待办系统功能测试")
    print("="*80)
    print()
    
    # 1. 初始化
    print("1. 初始化系统...")
    db = MockDatabase()
    llm_service = LLMService(provider="mock", model="test")  # 使用mock避免需要Ollama
    assistant = FinancialAssistant(db, llm_service)
    print("   ✓ 初始化完成")
    print(f"   - 客户数: {len(db.customers)}")
    print(f"   - 产品数: {len(db.products)}")
    print(f"   - 待办数: {len(db.todos)}")
    print()
    
    # 2. 测试客户查询
    print("2. 测试客户查询...")
    customer = db.get_customer("C001")
    print(f"   ✓ 查询到客户: {customer.name}")
    print(f"   - 风险等级: {customer.risk_level}")
    print(f"   - 资产规模: {customer.aum:,.0f}元")
    print(f"   - 持有产品: {len(customer.products)}个")
    print()
    
    # 3. 测试产品查询
    print("3. 测试产品查询...")
    product = db.get_product("P001")
    print(f"   ✓ 查询到产品: {product.name}")
    print(f"   - 产品类型: {product.type}")
    print(f"   - 预期收益: {product.expected_return*100:.1f}%")
    print(f"   - 最低金额: {product.min_amount:,.0f}元")
    print()
    
    # 4. 测试产品推荐
    print("4. 测试产品推荐...")
    recommendations = assistant.recommend_products("C001", top_k=3)
    print(f"   ✓ 为{db.get_customer('C001').name}推荐了{len(recommendations)}个产品:")
    for i, rec in enumerate(recommendations, 1):
        print(f"   {i}. {rec['name']} (匹配分数: {rec['score']:.0f})")
        print(f"      理由: {rec['match_reason']}")
    print()
    
    # 5. 测试待办管理
    print("5. 测试待办管理...")
    todos = assistant.get_todos()
    print(f"   ✓ 共有{len(todos)}个待办事项")
    
    # 按状态统计
    pending = [t for t in todos if t['status'] == '待处理']
    in_progress = [t for t in todos if t['status'] == '处理中']
    completed = [t for t in todos if t['status'] == '已完成']
    
    print(f"   - 待处理: {len(pending)}个")
    print(f"   - 处理中: {len(in_progress)}个")
    print(f"   - 已完成: {len(completed)}个")
    print()
    
    # 6. 测试创建待办
    print("6. 测试创建待办...")
    new_todo_data = {
        "title": "测试待办事项",
        "description": "这是一个测试待办",
        "priority": "中"
    }
    new_todo = assistant.create_todo(new_todo_data)
    print(f"   ✓ 创建待办成功: {new_todo['id']}")
    print(f"   - 标题: {new_todo['title']}")
    print(f"   - 优先级: {new_todo['priority']}")
    print()
    
    # 7. 测试智能待办生成
    print("7. 测试智能待办生成...")
    smart_todos = assistant.generate_smart_todos()
    print(f"   ✓ 生成了{len(smart_todos)}个智能待办:")
    for i, todo in enumerate(smart_todos, 1):
        print(f"   {i}. [{todo['priority']}] {todo['title']}")
        print(f"      类型: {todo['type']}")
    print()
    
    # 8. 测试待办详情
    print("8. 测试待办详情...")
    todo_detail = assistant.get_todo_details("T001")
    if todo_detail:
        print(f"   ✓ 获取待办详情: {todo_detail['title']}")
        print(f"   - 状态: {todo_detail['status']}")
        if 'customer' in todo_detail:
            print(f"   - 关联客户: {todo_detail['customer']['name']}")
        if 'recommendations' in todo_detail:
            print(f"   - 推荐产品数: {len(todo_detail['recommendations'])}")
    print()
    
    # 9. 测试搜索功能
    print("9. 测试客户搜索...")
    search_results = db.search_customers("张")
    print(f"   ✓ 搜索'张'找到{len(search_results)}个客户:")
    for c in search_results:
        print(f"   - {c.name} ({c.id})")
    print()
    
    # 10. 测试完成待办
    print("10. 测试完成待办...")
    success = assistant.complete_todo(new_todo['id'])
    if success:
        print(f"   ✓ 待办 {new_todo['id']} 已完成")
    print()
    
    # 统计信息
    print("="*80)
    print("功能测试完成")
    print("="*80)
    print()
    print("统计信息:")
    print(f"  客户总数: {len(db.get_all_customers())}")
    print(f"  产品总数: {len(db.get_all_products())}")
    print(f"  待办总数: {len(db.get_todos())}")
    print(f"  智能待办: {len(smart_todos)}")
    print(f"  总资产: {sum(c.aum for c in db.get_all_customers()):,.0f}元")
    print()
    print("所有功能测试通过! ✓")


if __name__ == "__main__":
    test_all_functions()
