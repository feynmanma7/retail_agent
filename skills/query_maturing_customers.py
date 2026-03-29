"""
查询理财产品到期客户的Skill
"""
import json
from agent_core import Skill


class QueryMaturingCustomers(Skill):
    """查询未来N天内理财产品到期客户"""
    
    parameters = {
        'type': 'object',
        'properties': {
            'days': {
                'type': 'integer',
                'description': '查询未来多少天内到期的客户'
            }
        },
        'required': ['days']
    }
    
    def __init__(self):
        super().__init__()
        self.name = "query_maturing_customers"
    
    def execute(self, days: int) -> dict:
        """
        查询未来N天内理财产品到期客户
        
        在实际场景中，这里会连接数据库查询真实数据
        这里使用模拟数据演示
        """
        print(f"正在查询未来{days}天内理财产品到期客户...")
        
        # 模拟数据库查询结果
        mock_data = {
            7: [
                {
                    "customer_id": "C001",
                    "customer_name": "张三",
                    "phone": "138****1234",
                    "expiring_product": "稳健理财A",
                    "expire_date": "2026-03-30",
                    "maturity_amount": 50000.00
                },
                {
                    "customer_id": "C002",
                    "customer_name": "李四",
                    "phone": "139****5678",
                    "expiring_product": "稳健理财B",
                    "expire_date": "2026-03-31",
                    "maturity_amount": 120000.00
                },
                {
                    "customer_id": "C003",
                    "customer_name": "王五",
                    "phone": "137****9012",
                    "expiring_product": "定期理财C",
                    "expire_date": "2026-04-01",
                    "maturity_amount": 80000.00
                }
            ],
            30: [
                {
                    "customer_id": "C001",
                    "customer_name": "张三",
                    "phone": "138****1234",
                    "expiring_product": "稳健理财A",
                    "expire_date": "2026-03-30",
                    "maturity_amount": 50000.00
                },
                {
                    "customer_id": "C002",
                    "customer_name": "李四",
                    "phone": "139****5678",
                    "expiring_product": "稳健理财B",
                    "expire_date": "2026-03-31",
                    "maturity_amount": 120000.00
                },
                {
                    "customer_id": "C003",
                    "customer_name": "王五",
                    "phone": "137****9012",
                    "expiring_product": "定期理财C",
                    "expire_date": "2026-04-01",
                    "maturity_amount": 80000.00
                },
                {
                    "customer_id": "C004",
                    "customer_name": "赵六",
                    "phone": "136****3456",
                    "expiring_product": "大额存单D",
                    "expire_date": "2026-04-15",
                    "maturity_amount": 200000.00
                },
                {
                    "customer_id": "C005",
                    "customer_name": "钱七",
                    "phone": "135****7890",
                    "expiring_product": "定期理财E",
                    "expire_date": "2026-04-20",
                    "maturity_amount": 150000.00
                }
            ]
        }
        
        # 根据days参数返回对应数据
        if days in mock_data:
            result = mock_data[days]
        else:
            # 如果没有预置数据，使用默认数据
            result = mock_data[7]
        
        print(f"查询完成，找到 {len(result)} 位到期客户")
        
        return {
            "count": len(result),
            "customers": result
        }


# 实际项目中可以这样从数据库查询
def query_from_database(days: int) -> list:
    """
    实际从数据库查询的函数示例
    
    def query_from_database(days: int) -> list:
        import sqlite3
        conn = sqlite3.connect('financial.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT c.customer_id, c.customer_name, c.phone,
                   p.product_name, p.maturity_date, p.amount
            FROM customers c
            JOIN products p ON c.customer_id = p.customer_id
            WHERE p.maturity_date <= date('now', '+' || ? || ' days')
            AND p.status = 'active'
        ''', (days,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                'customer_id': row[0],
                'customer_name': row[1],
                'phone': row[2],
                'expiring_product': row[3],
                'expire_date': row[4],
                'maturity_amount': row[5]
            }
            for row in rows
        ]
    """
    pass
