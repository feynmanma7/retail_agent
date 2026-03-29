"""
产品推荐Skill
"""
from typing import Dict, Any, List
from agent_core import Skill


class RecommendProducts(Skill):
    """基于客户特征生成推荐产品清单"""
    
    parameters = {
        'type': 'object',
        'properties': {
            'customer_features': {
                'type': 'object',
                'description': '客户特征分析结果'
            }
        },
        'required': ['customer_features']
    }
    
    def __init__(self):
        super().__init__()
        self.name = "recommend_products"
        
        # 产品库
        self.product_catalog = {
            "high_risk": {
                "name": "进取型混合基金A",
                "type": "基金",
                "min_amount": 50000,
                "expected_return": "8-12%",
                "risk_level": "R4",
                "term": "开放式",
                "description": "适合追求高收益的客户"
            },
            "medium_risk": {
                "name": "稳健型理财B",
                "type": "理财",
                "min_amount": 10000,
                "expected_return": "4-6%",
                "risk_level": "R3",
                "term": "180天",
                "description": "适合稳健型客户"
            },
            "low_risk": {
                "name": "定期存款C",
                "type": "存款",
                "min_amount": 1000,
                "expected_return": "2.5-3%",
                "risk_level": "R1",
                "term": "365天",
                "description": "适合保守型客户"
            },
            "structured_deposit": {
                "name": "结构性存款D",
                "type": "存款",
                "min_amount": 50000,
                "expected_return": "3-5%",
                "risk_level": "R2",
                "term": "90天",
                "description": "本金保障型结构存款"
            },
            "wealth_management": {
                "name": "尊享理财E",
                "type": "理财",
                "min_amount": 100000,
                "expected_return": "5-7%",
                "risk_level": "R3",
                "term": "365天",
                "description": "VIP专属理财"
            }
        }
    
    def execute(self, customer_features: Dict[str, Any]) -> dict:
        """
        基于客户特征推荐产品
        
        Args:
            customer_features: 客户特征分析结果
        
        Returns:
            推荐产品列表
        """
        print("正在为客户推荐产品...")
        
        # 根据客户特征选择推荐策略
        avg_amount = customer_features.get('avg_maturity_amount', 0)
        risk_pref = customer_features.get('risk_preference', {})
        
        # 确定主要风险偏好
        main_risk = max(risk_pref.items(), key=lambda x: x[1])[0] if risk_pref else 'moderate'
        
        recommended = []
        
        # 策略1: 根据金额推荐
        if avg_amount >= 100000:
            recommended.append(self.product_catalog['wealth_management'])
            recommended.append(self.product_catalog['structured_deposit'])
        elif avg_amount >= 50000:
            recommended.append(self.product_catalog['structured_deposit'])
            recommended.append(self.product_catalog['medium_risk'])
        else:
            recommended.append(self.product_catalog['low_risk'])
        
        # 策略2: 根据风险偏好推荐
        if main_risk == 'conservative':
            if self.product_catalog['low_risk'] not in recommended:
                recommended.append(self.product_catalog['low_risk'])
        elif main_risk == 'aggressive':
            if self.product_catalog['high_risk'] not in recommended:
                recommended.append(self.product_catalog['high_risk'])
        
        # 限制推荐数量
        recommended = recommended[:3]
        
        result = {
            "recommendation_count": len(recommended),
            "customer_segment": self._segment_customer(avg_amount, main_risk),
            "products": recommended,
            "recommendation_reason": self._generate_reason(avg_amount, main_risk)
        }
        
        print(f"推荐完成，为客户推荐 {len(recommended)} 款产品:")
        for i, product in enumerate(recommended, 1):
            print(f"  {i}. {product['name']} - {product['expected_return']} ({product['risk_level']})")
        
        return result
    
    def _segment_customer(self, avg_amount: float, main_risk: str) -> str:
        """客户分群"""
        if avg_amount >= 100000:
            return "高净值客户"
        elif avg_amount >= 50000:
            return "中高端客户"
        else:
            return "大众客户"
    
    def _generate_reason(self, avg_amount: float, main_risk: str) -> str:
        """生成推荐理由"""
        reasons = []
        
        if avg_amount >= 100000:
            reasons.append("客户资金规模较大，推荐VIP专属产品")
        elif avg_amount >= 50000:
            reasons.append("客户资金规模中等，推荐稳健型产品")
        
        if main_risk == 'conservative':
            reasons.append("客户风险偏好保守，推荐低风险产品")
        elif main_risk == 'moderate':
            reasons.append("客户风险偏好稳健，推荐平衡型产品")
        elif main_risk == 'aggressive':
            reasons.append("客户风险偏好积极，可推荐进取型产品")
        
        return "; ".join(reasons)


# 实际项目中可以调用机器学习模型进行推荐
def ml_based_recommendation(customer_features: Dict) -> List[Dict]:
    """
    基于机器学习模型的产品推荐
    
    def ml_based_recommendation(customer_features: Dict) -> List[Dict]:
        import pickle
        
        # 加载训练好的模型
        with open('product_recommendation_model.pkl', 'rb') as f:
            model = pickle.load(f)
        
        # 准备特征
        features = [
            customer_features['avg_maturity_amount'],
            customer_features['risk_preference']['conservative'],
            customer_features['risk_preference']['moderate'],
            customer_features['risk_preference']['aggressive']
        ]
        
        # 模型预测
        prediction = model.predict([features])[0]
        
        # 返回推荐产品
        product_catalog = load_product_catalog()
        return [product_catalog[pid] for pid in prediction]
    """
    pass
