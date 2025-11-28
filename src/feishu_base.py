"""
飞书多维表格 API 集成
"""
import requests
import time
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from loguru import logger


class FeishuBase:
    """飞书多维表格操作"""
    
    def __init__(self, app_id: str, app_secret: str, base_token: str,
                 config_table_id: str, opportunities_table_id: str):
        self.app_id = app_id
        self.app_secret = app_secret
        self.base_token = base_token
        self.config_table_id = config_table_id
        self.opportunities_table_id = opportunities_table_id
        
        self.access_token = None
        self.token_expires_at = 0
    
    def _get_access_token(self) -> str:
        """获取访问令牌"""
        # 如果 token 还有效，直接返回
        if self.access_token and time.time() < self.token_expires_at:
            return self.access_token
        
        # 获取新 token
        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        headers = {
            "Content-Type": "application/json; charset=utf-8"
        }
        data = {
            "app_id": self.app_id,
            "app_secret": self.app_secret
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if result.get('code') == 0:
                self.access_token = result['tenant_access_token']
                # token 有效期通常是 2 小时，提前 5 分钟刷新
                self.token_expires_at = time.time() + 7200 - 300
                return self.access_token
            else:
                raise Exception(f"获取 token 失败: {result.get('msg')}")
        except Exception as e:
            logger.error(f"获取飞书访问令牌失败: {e}")
            raise
    
    def get_enabled_seed_words(self) -> List[str]:
        """
        获取启用的词根列表
        
        Returns:
            List[str]: 词根列表
        """
        try:
            token = self._get_access_token()
            url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{self.base_token}/tables/{self.config_table_id}/records"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json; charset=utf-8"
            }
            
            params = {
                "filter": 'AND(CurrentValue.[启用状态]="启用")',  # 只获取启用的
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if result.get('code') == 0:
                seed_words = []
                for record in result.get('data', {}).get('items', []):
                    # 根据实际字段名调整（支持多种可能的字段名）
                    fields = record.get('fields', {})
                    seed_word = (
                        fields.get('词根') or 
                        fields.get('seed_word') or 
                        fields.get('name') or
                        fields.get('word') or
                        list(fields.values())[0] if fields else None  # 取第一个字段作为备选
                    )
                    if seed_word and isinstance(seed_word, str):
                        seed_words.append(seed_word)
                return seed_words
            else:
                logger.error(f"获取词根失败: {result.get('msg')}")
                return []
        except Exception as e:
            logger.error(f"获取词根列表失败: {e}")
            return []
    
    def get_recent_keywords(self, days: int = 30) -> set:
        """
        获取最近 N 天的关键词（用于去重）
        
        Args:
            days: 天数
            
        Returns:
            set: 关键词集合（小写）
        """
        try:
            token = self._get_access_token()
            url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{self.base_token}/tables/{self.opportunities_table_id}/records"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json; charset=utf-8"
            }
            
            # 计算日期范围
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            params = {
                "filter": f'AND(CurrentValue.[发现日期]>="{start_date.strftime("%Y-%m-%d")}")',
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if result.get('code') == 0:
                keywords = set()
                for record in result.get('data', {}).get('items', []):
                    fields = record.get('fields', {})
                    keyword = fields.get('关键词') or fields.get('keyword')
                    if keyword:
                        keywords.add(keyword.lower())
                return keywords
            else:
                logger.error(f"获取历史关键词失败: {result.get('msg')}")
                return set()
        except Exception as e:
            logger.error(f"获取历史关键词失败: {e}")
            return set()
    
    def add_opportunity(self, opportunity: Dict) -> bool:
        """
        添加选品机会到多维表格
        
        Args:
            opportunity: 机会数据
            
        Returns:
            bool: 是否成功
        """
        try:
            token = self._get_access_token()
            url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{self.base_token}/tables/{self.opportunities_table_id}/records"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json; charset=utf-8"
            }
            
            # 构建字段数据（根据实际字段名调整）
            # 注意：字段名需要与飞书表格中的字段名完全一致
            fields = {
                "关键词": opportunity.get('keyword', ''),
                "来源词根": opportunity.get('seed_word', ''),
                "飙升幅度": int(opportunity.get('growth_rate', 0)),  # 确保是数字
                "工具属性": self._format_tool_score(opportunity.get('tool_score', 0)),
                "用户意图": opportunity.get('intent', ''),
                "MVP建议": opportunity.get('mvp_idea', ''),
                "发现日期": opportunity.get('discovered_at', datetime.now().isoformat())[:10],  # 只取日期部分
                "状态": opportunity.get('status', '🆕 待看'),
            }
            
            # 如果字段名不同，可以在这里映射
            # 例如：如果你的飞书表格字段名是英文
            # fields = {
            #     "keyword": opportunity.get('keyword', ''),
            #     "seed_word": opportunity.get('seed_word', ''),
            #     ...
            # }
            
            data = {
                "fields": fields
            }
            
            response = requests.post(url, headers=headers, json=data, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if result.get('code') == 0:
                return True
            else:
                logger.error(f"添加机会失败: {result.get('msg')}")
                return False
        except Exception as e:
            logger.error(f"添加机会到飞书失败: {e}")
            return False
    
    def _format_tool_score(self, score: int) -> str:
        """格式化工具属性分数"""
        if score >= 5:
            return "⭐⭐⭐⭐⭐ (强)"
        elif score >= 4:
            return "⭐⭐⭐⭐ (较强)"
        elif score >= 3:
            return "⭐⭐⭐ (中等)"
        elif score >= 2:
            return "⭐⭐ (较弱)"
        else:
            return "⭐ (弱)"
    
    def get_opportunities(self, status: Optional[str] = None, limit: int = 100) -> List[Dict]:
        """
        获取选品机会列表
        
        Args:
            status: 状态筛选（可选）
            limit: 限制数量
            
        Returns:
            List[Dict]: 机会列表
        """
        try:
            token = self._get_access_token()
            url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{self.base_token}/tables/{self.opportunities_table_id}/records"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json; charset=utf-8"
            }
            
            params = {
                "page_size": limit,
            }
            
            if status:
                params["filter"] = f'CurrentValue.[状态]="{status}"'
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if result.get('code') == 0:
                opportunities = []
                for record in result.get('data', {}).get('items', []):
                    fields = record.get('fields', {})
                    opportunities.append({
                        'record_id': record.get('record_id'),
                        'keyword': fields.get('关键词') or fields.get('keyword', ''),
                        'seed_word': fields.get('来源词根') or fields.get('seed_word', ''),
                        'growth_rate': fields.get('飙升幅度') or fields.get('growth_rate', 0),
                        'tool_score': fields.get('工具属性') or '',
                        'intent': fields.get('用户意图') or fields.get('intent', ''),
                        'mvp_idea': fields.get('MVP建议') or fields.get('mvp_idea', ''),
                        'discovered_at': fields.get('发现日期') or fields.get('discovered_at', ''),
                        'status': fields.get('状态') or fields.get('status', ''),
                    })
                return opportunities
            else:
                logger.error(f"获取机会列表失败: {result.get('msg')}")
                return []
        except Exception as e:
            logger.error(f"获取机会列表失败: {e}")
            return []

