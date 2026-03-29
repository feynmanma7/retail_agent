"""
生成营销策略Skill
"""
from typing import Dict, Any
from agent_core import Skill


class GenerateMarketingStrategy(Skill):
    """生成营销策略建议"""
    
    parameters = {
        'type': 'object',
        'properties': {
            'customer_features': {
                'type': 'object',
                'description': '客户特征分析结果'
            },
            'recommended_products': {
                'type': 'array',
                'description': '推荐产品列表'
            }
        },
        'required': ['customer_features', 'recommended_products']
    }
    
    def __init__(self):
        super().__init__()
        self.name = "generate_marketing_strategy"
    
    def execute(self, customer_features: Dict[str, Any], 
                recommended_products: list) -> dict:
        """
        生成营销策略建议
        
        Args:
            customer_features: 客户特征
            recommended_products: 推荐产品列表
        
        Returns:
            营销策略
        """
        print("正在生成营销策略...")
        
        customer_count = customer_features.get('total_count', 0)
        total_amount = customer_features.get('total_maturity_amount', 0)
        avg_amount = customer_features.get('avg_maturity_amount', 0)
        
        # 生成核心策略
        strategy = {
            "overall_strategy": self._generate_overall_strategy(customer_features),
            "priority": self._determine_priority(total_amount),
            "tactics": self._generate_tactics(customer_features, recommended_products),
            "channel_recommendations": self._recommend_channels(customer_features),
            "timing": self._recommend_timing(),
            "expected_outcomes": self._estimate_outcomes(customer_count, total_amount, recommended_products),
            "kpis": self._define_kpis(customer_count, total_amount)
        }
        
        print("营销策略生成完成")
        print(strategy)
        return strategy
    
    def _generate_overall_strategy(self, customer_features: Dict) -> str:
        """生成整体策略"""
        total_count = customer_features.get('total_count', 0)
        avg_amount = customer_features.get('avg_maturity_amount', 0)
        
        if total_count >= 5 and avg_amount >= 100000:
            return "重点营销策略：集中资源重点跟进，提供专属服务方案"
        elif total_count >= 5:
            return "批量营销策略：批量短信+电话跟进，提高覆盖效率"
        elif avg_amount >= 100000:
            return "精准营销策略：一对一专属服务，定制化推荐"
        else:
            return "常规营销策略：标准化流程，提升转化率"
    
    def _determine_priority(self, total_amount: float) -> str:
        """确定优先级"""
        if total_amount >= 500000:
            return "最高优先级 - 需要重点跟进"
        elif total_amount >= 200000:
            return "高优先级 - 优先处理"
        else:
            return "常规优先级 - 按流程处理"
    
    def _generate_tactics(self, customer_features: Dict, products: list) -> list:
        """生成具体战术"""
        tactics = []
        
        # 根据客户特征生成战术
        amount_dist = customer_features.get('amount_distribution', {})
        
        if amount_dist.get('high', 0) > 0:
            tactics.append({
                "tactic": "VIP专属服务",
                "action": "为高资产客户安排专属客户经理",
                "target": "高资产客户",
                "expected_impact": "提升高端客户留存率"
            })
        
        if amount_dist.get('medium', 0) > 0:
            tactics.append({
                "tactic": "产品组合推荐",
                "action": "推荐产品组合方案，分散风险提升收益",
                "target": "中资产客户",
                "expected_impact": "提高单客产品持有数量"
            })
        
        tactics.append({
            "tactic": "到期提醒服务",
            "action": "产品到期前3天发送提醒，并提供续购方案",
            "target": "所有客户",
            "expected_impact": "减少资金流失"
        })
        
        tactics.append({
            "tactic": "优惠活动推广",
            "action": "为到期客户推荐新客户专属优惠",
            "target": "所有客户",
            "expected_impact": "提升转化率"
        })
        
        return tactics
    
    def _recommend_channels(self, customer_features: Dict) -> list:
        """推荐营销渠道"""
        channels = []
        
        total_count = customer_features.get('total_count', 0)
        
        if total_count >= 5:
            channels.append({
                "channel": "短信营销",
                "priority": "高",
                "reason": "批量触达，成本低",
                "content": "产品到期提醒+产品推荐"
            })
        
        channels.append({
            "channel": "电话营销",
            "priority": "高",
            "reason": "个性化沟通，转化率高",
            "content": "一对一产品介绍和答疑"
        })
        
        channels.append({
            "channel": "APP推送",
            "priority": "中",
            "reason": "及时触达，打开率较高",
            "content": "产品推荐详情页面"
        })
        
        if total_count <= 3:
            channels.append({
                "channel": "线下拜访",
                "priority": "中",
                "reason": "深度沟通，建立信任",
                "content": "专属理财顾问上门服务"
            })
        
        return channels
    
    def _recommend_timing(self) -> dict:
        """推荐营销时机"""
        return {
            "pre_maturity": {
                "timing": "到期前3-7天",
                "action": "发送到期提醒",
                "purpose": "提前规划，减少流失"
            },
            "on_maturity": {
                "timing": "到期当天",
                "action": "主动联系推荐续购",
                "purpose": "把握最佳转化时机"
            },
            "post_maturity": {
                "timing": "到期后1-3天",
                "action": "跟进未续购客户",
                "purpose": "二次营销"
            }
        }
    
    def _estimate_outcomes(self, customer_count: int, total_amount: float, 
                          products: list) -> dict:
        """预估营销效果"""
        conversion_rate = 0.4  # 假设40%转化率
        estimated_conversions = int(customer_count * conversion_rate)
        estimated_amount = total_amount * conversion_rate
        
        return {
            "target_customers": customer_count,
            "expected_conversion_rate": f"{conversion_rate*100:.0f}%",
            "expected_converted_customers": estimated_conversions,
            "expected_renewal_amount": round(estimated_amount, 2),
            "recommended_products": len(products),
            "timeframe": "7-14天"
        }
    
    def _define_kpis(self, customer_count: int, total_amount: float) -> list:
        """定义关键绩效指标"""
        return [
            {
                "metric": "联系覆盖率",
                "target": "100%",
                "description": "联系到期客户的比例"
            },
            {
                "metric": "续购转化率",
                "target": "40%",
                "description": "续购客户占比"
            },
            {
                "metric": "资金留存率",
                "target": "70%",
                "description": "留存资金比例"
            },
            {
                "metric": "人均产品持有数",
                "target": "2.5",
                "description": "平均每人持有产品数量"
            },
            {
                "metric": "客户满意度",
                "target": "90%",
                "description": "客户满意度评分"
            }
        ]
