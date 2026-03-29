"""
理财待办系统 API 服务
提供RESTful API接口
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from financial_todos import MockDatabase, LLMService, FinancialAssistant


# 创建Flask应用
app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 初始化服务
db = MockDatabase()
llm_service = LLMService(provider="ollama", model="qwen3:0.6b")
assistant = FinancialAssistant(db, llm_service)


# =========================
# 健康检查
# =========================

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        "status": "ok",
        "service": "Financial Todo System",
        "version": "1.0.0",
        "llm_available": llm_service.client is not None
    })


# =========================
# 客户相关接口
# =========================

@app.route('/api/customers', methods=['GET'])
def get_customers():
    """获取所有客户"""
    customers = [c.to_dict() for c in db.get_all_customers()]
    return jsonify({
        "success": True,
        "data": customers,
        "count": len(customers)
    })


@app.route('/api/customers/<customer_id>', methods=['GET'])
def get_customer(customer_id):
    """获取单个客户信息"""
    customer = db.get_customer(customer_id)
    if not customer:
        return jsonify({
            "success": False,
            "error": "Customer not found"
        }), 404
    
    return jsonify({
        "success": True,
        "data": customer.to_dict()
    })


@app.route('/api/customers/search', methods=['GET'])
def search_customers():
    """搜索客户"""
    keyword = request.args.get('keyword', '')
    customers = db.search_customers(keyword)
    
    return jsonify({
        "success": True,
        "data": [c.to_dict() for c in customers],
        "count": len(customers)
    })


# =========================
# 产品相关接口
# =========================

@app.route('/api/products', methods=['GET'])
def get_products():
    """获取所有产品"""
    products = [p.to_dict() for p in db.get_all_products()]
    return jsonify({
        "success": True,
        "data": products,
        "count": len(products)
    })


@app.route('/api/products/<product_id>', methods=['GET'])
def get_product(product_id):
    """获取单个产品信息"""
    product = db.get_product(product_id)
    if not product:
        return jsonify({
            "success": False,
            "error": "Product not found"
        }), 404
    
    return jsonify({
        "success": True,
        "data": product.to_dict()
    })


# =========================
# 产品推荐接口
# =========================

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    """获取产品推荐"""
    customer_id = request.args.get('customer_id', '')
    top_k = int(request.args.get('top_k', 3))
    
    if not customer_id:
        return jsonify({
            "success": False,
            "error": "customer_id is required"
        }), 400
    
    recommendations = assistant.recommend_products(customer_id, top_k)
    
    return jsonify({
        "success": True,
        "data": recommendations,
        "count": len(recommendations)
    })


# =========================
# 待办事项接口
# =========================

@app.route('/api/todos', methods=['GET'])
def get_todos():
    """获取待办列表"""
    filters = {}
    
    if request.args.get('status'):
        filters['status'] = request.args.get('status')
    if request.args.get('priority'):
        filters['priority'] = request.args.get('priority')
    if request.args.get('customer_id'):
        filters['customer_id'] = request.args.get('customer_id')
    
    todos = assistant.get_todos(filters if filters else None)
    
    return jsonify({
        "success": True,
        "data": todos,
        "count": len(todos)
    })


@app.route('/api/todos/<todo_id>', methods=['GET'])
def get_todo_detail(todo_id):
    """获取待办详情"""
    todo_detail = assistant.get_todo_details(todo_id)
    
    if not todo_detail:
        return jsonify({
            "success": False,
            "error": "Todo not found"
        }), 404
    
    return jsonify({
        "success": True,
        "data": todo_detail
    })


@app.route('/api/todos', methods=['POST'])
def create_todo():
    """创建待办事项"""
    try:
        data = request.get_json()
        
        todo = assistant.create_todo(data)
        
        return jsonify({
            "success": True,
            "data": todo,
            "message": "Todo created successfully"
        }), 201
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400


@app.route('/api/todos/<todo_id>/complete', methods=['PUT'])
def complete_todo(todo_id):
    """完成待办事项"""
    success = assistant.complete_todo(todo_id)
    
    if not success:
        return jsonify({
            "success": False,
            "error": "Todo not found"
        }), 404
    
    return jsonify({
        "success": True,
        "message": "Todo completed successfully"
    })


# =========================
# 智能生成接口
# =========================

@app.route('/api/smart-todos', methods=['GET'])
def get_smart_todos():
    """获取智能生成的待办"""
    smart_todos = assistant.generate_smart_todos()
    
    return jsonify({
        "success": True,
        "data": smart_todos,
        "count": len(smart_todos)
    })


# =========================
# 智能问答接口
# =========================

@app.route('/api/ask', methods=['POST'])
def ask_question():
    """智能问答"""
    try:
        data = request.get_json()
        question = data.get('question', '')
        
        if not question:
            return jsonify({
                "success": False,
                "error": "question is required"
            }), 400
        
        answer = assistant.answer_question(question)
        
        return jsonify({
            "success": True,
            "data": {
                "question": question,
                "answer": answer
            }
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# =========================
# 统计信息接口
# =========================

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """获取统计信息"""
    todos = db.get_todos()
    customers = db.get_all_customers()
    products = db.get_all_products()
    
    # 待办统计
    pending_todos = [t for t in todos if t.status.value == "待处理"]
    in_progress_todos = [t for t in todos if t.status.value == "处理中"]
    completed_todos = [t for t in todos if t.status.value == "已完成"]
    
    # 客户资产统计
    total_aum = sum(c.aum for c in customers)
    
    # 智能待办
    smart_todos = assistant.generate_smart_todos()
    
    return jsonify({
        "success": True,
        "data": {
            "todos": {
                "total": len(todos),
                "pending": len(pending_todos),
                "in_progress": len(in_progress_todos),
                "completed": len(completed_todos)
            },
            "customers": {
                "total": len(customers),
                "total_aum": total_aum
            },
            "products": {
                "total": len(products)
            },
            "smart_todos": {
                "generated": len(smart_todos)
            }
        }
    })


# =========================
# 错误处理
# =========================

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "Resource not found"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500


# =========================
# 启动服务
# =========================

if __name__ == '__main__':
    print("="*80)
    print("理财待待办系统 API 服务")
    print("="*80)
    print()
    print("API文档:")
    print("  健康检查: GET /api/health")
    print("  客户列表: GET /api/customers")
    print("  客户详情: GET /api/customers/<customer_id>")
    print("  搜索客户: GET /api/customers/search?keyword=xxx")
    print("  产品列表: GET /api/products")
    print("  产品推荐: GET /api/recommendations?customer_id=C001&top_k=3")
    print("  待办列表: GET /api/todos")
    print("  待办详情: GET /api/todos/<todo_id>")
    print("  创建待办: POST /api/todos")
    print("  完成待办: PUT /api/todos/<todo_id>/complete")
    print("  智能待办: GET /api/smart-todos")
    print("  智能问答: POST /api/ask")
    print("  统计信息: GET /api/statistics")
    print()
    print("服务地址: http://localhost:5000")
    print("="*80)
    print()
    
    app.run(host='0.0.0.0', port=5000, debug=True)
