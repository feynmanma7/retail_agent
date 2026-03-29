"""
分析客户特征的Skill
"""
from typing import List, Dict, Any
from agent_core import Skill


class AnalyzeCustomerProfile(Skill):
    """分析客户群体特征（资产规模、风险等级、年龄段、持仓结构等）"""
    
    parameters = {
        'type': 'object',
        'properties': {
            'customer_list': {
                'type': 'array',
                'description': '客户列表'
            }
        },
        'required': ['customer_list']
    }
    
    def __init__(self):
        super().__init__()
        self.name = "analyze_customer_profile"
    
    def execute(self, customer_list: List[Dict[str, Any]]) -> dict:
        """
        分析客户群体特征
        
        Args:
            customer_list: 客户列表，每个客户包含基本信息
        
        Returns:
            客户群体特征分析结果
        """
        print("正在分析客户群体特征...")
        
        if not customer_list:
            return {
                "total_count": 0,
                "message": "无客户数据"
            }
        
        # 计算统计数据
        total_amount = sum(customer.get('maturity_amount', 0) for customer in customer_list)
        avg_amount = total_amount / len(customer_list) if customer_list else 0
        
        # 模拟更详细的客户特征分析
        # 在实际场景中，这里会查询客户的详细信息（年龄、资产、风险偏好等）
        
        analysis_result = {
            "total_count": len(customer_list),
            "total_maturity_amount": total_amount,
            "avg_maturity_amount": round(avg_amount, 2),
            "amount_distribution": {
                "high": sum(1 for c in customer_list if c.get('maturity_amount', 0) >= 100000),
                "medium": sum(1 for c in customer_list if 50000 <= c.get('maturity_amount', 0) < 100000),
                "low": sum(1 for c in customer_list if c.get('maturity_amount', 0) < 50000)
            },
            "age_distribution": {
                "18-30": 1,  # 模拟数据
                "31-45": 2,
                "46-60": 0,
                "60+": 0
            },
            "risk_preference": {
                "conservative": 1,  # 保守型
                "moderate": 2,     # 稳健型
                "aggressive": 0    # 激进型
            },
            "asset_structure": {
                "savings_ratio": 0.3,    # 存款占比
                "fund_ratio": 0.4,       # 基金占比
                "insurance_ratio": 0.2,  # 保险占比
                "other_ratio": 0.1       # 其他占比
            },
            "customer_ids": [c.get('customer_id') for c in customer_list]
        }
        
        print(f"分析完成:")
        print(f"  - 客户总数: {analysis_result['total_count']}")
        print(f"  - 到期总金额: {analysis_result['total_maturity_amount']:,.2f}")
        print(f"  - 平均金额: {analysis_result['avg_maturity_amount']:,.2f}")
        print(f"  - 高资产客户: {analysis_result['amount_distribution']['high']}人")
        print(f"  - 中资产客户: {analysis_result['amount_distribution']['medium']}人")
        print(f"  - 低资产客户: {analysis_result['amount_distribution']['low']}人")
        
        return analysis_result


# 实际项目中可以这样从数据库查询客户详细信息
def get_customer_detailed_profile(customer_ids: List[str]) -> dict:
    """
    从数据库查询客户详细信息
    
    def get_customer_detailed_profile(customer_ids: List[str]) -> dict:
        import sqlite3
        
        placeholders = ','.join(['?' for _ in customer_ids])
        
        conn = sqlite3.connect('financial.db')
        cursor = conn.cursor()
        
        # 查询客户基本信息
        cursor.execute(f'''
            SELECT customer_id, age, risk_level, total_assets, 
                   occupation, education_level
            FROM customer_profiles
            WHERE customer_id IN ({placeholders})
        ''', customer_ids)
        
        profiles = cursor.fetchall()
        conn.close()
        
        # 计算统计数据
        total_assets = sum(p[3] for p in profiles)
        
        return {
            'total_count': len(profiles),
            'total_assets': total_assets,
            'avg_age': sum(p[1] for p in profiles) / len(profiles) if profiles else 0,
            'risk_distribution': {
                'R1': sum(1 for p in profiles if p[2] == 'R1'),
                'R2': sum(1 for p in profiles if p[2] == 'R2'),
                'R3': sum(1 for p in profiles if p[2] == 'R3')
            }
        }
    """
    pass
