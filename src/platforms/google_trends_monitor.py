"""
Google Trends 监控模块
监控 Roblox 相关的搜索趋势
"""
from typing import List, Dict
from loguru import logger
from datetime import datetime
from pytrends.request import TrendReq
from ..config import Config


class GoogleTrendsMonitor:
    """Google Trends 监控"""
    
    def __init__(self, config: Config):
        self.config = config
        self.platform_config = config.get_platform_config('google_trends')
        
        # 初始化 pytrends
        self.pytrends = TrendReq(
            hl=self.platform_config.get('hl', 'en-US'),
            tz=self.platform_config.get('tz', 360)
        )
        
        # 监控的关键词
        self.base_keywords = self.platform_config.get('base_keywords', [
            'roblox codes',
            'roblox new game',
            'roblox codes 2024'
        ])
        
        # 地区代码
        self.region = self.platform_config.get('region', 'united_states')
    
    def fetch_rising_queries(self) -> List[Dict]:
        """
        获取飙升的搜索查询
        
        Returns:
            List[Dict]: 包含趋势信息的列表
        """
        all_trends = []
        
        for keyword in self.base_keywords:
            try:
                trends = self._get_related_queries(keyword)
                all_trends.extend(trends)
                logger.info(f"从 Google Trends 获取了 {len(trends)} 个相关查询（关键词: {keyword}）")
            except Exception as e:
                logger.error(f"Google Trends 查询 '{keyword}' 失败: {e}")
        
        # 过滤和排序
        filtered = self._filter_roblox_trends(all_trends)
        sorted_trends = sorted(
            filtered,
            key=lambda x: x.get('growth_score', 0),
            reverse=True
        )
        
        return sorted_trends
    
    def _get_related_queries(self, keyword: str) -> List[Dict]:
        """获取相关查询"""
        try:
            # 构建 payload
            self.pytrends.build_payload(
                [keyword],
                cat=0,  # 所有分类
                timeframe='now 7-d',  # 过去7天
                geo='US'  # 美国
            )
            
            # 获取相关查询
            related_queries = self.pytrends.related_queries()
            
            trends = []
            
            if keyword in related_queries:
                # 获取飙升查询（Rising）
                rising = related_queries[keyword].get('rising')
                if rising is not None and not rising.empty:
                    for _, row in rising.iterrows():
                        trends.append({
                            'query': row['query'],
                            'value': row.get('value', 0),  # 增长率
                            'base_keyword': keyword,
                            'type': 'rising',
                            'platform': 'google_trends',
                            'detected_at': datetime.now().isoformat()
                        })
                
                # 获取热门查询（Top）
                top = related_queries[keyword].get('top')
                if top is not None and not top.empty:
                    for _, row in top.head(10).iterrows():  # 只取前10
                        trends.append({
                            'query': row['query'],
                            'value': row.get('value', 0),  # 搜索量
                            'base_keyword': keyword,
                            'type': 'top',
                            'platform': 'google_trends',
                            'detected_at': datetime.now().isoformat()
                        })
            
            return trends
            
        except Exception as e:
            logger.error(f"获取相关查询失败: {e}")
            return []
    
    def _filter_roblox_trends(self, trends: List[Dict]) -> List[Dict]:
        """过滤出 Roblox 相关趋势"""
        filtered = []
        
        # 游戏关键词
        game_keywords = ['brainrot', 'rng', 'tycoon', 'find the', 'obtain', 'simulator']
        
        for trend in trends:
            query = trend.get('query', '').lower()
            
            # 必须包含 roblox 或相关词
            if 'roblox' not in query and 'code' not in query:
                continue
            
            # 计算增长分数
            growth_score = 0.0
            
            # Rising 查询的分数更高
            if trend.get('type') == 'rising':
                value = trend.get('value', 0)
                # value 通常是增长率（如 +5000%）
                if isinstance(value, (int, float)):
                    growth_score = min(value / 1000.0, 1.0)  # 归一化
                else:
                    growth_score = 0.5  # 默认值
            else:
                # Top 查询的分数较低
                growth_score = 0.3
            
            # 如果包含游戏关键词，加分
            if any(keyword in query for keyword in game_keywords):
                growth_score += 0.2
            
            # 如果包含 "codes"，加分
            if 'code' in query:
                growth_score += 0.1
            
            trend['growth_score'] = min(growth_score, 1.0)
            
            # 只保留分数 >= 0.3 的
            if growth_score >= 0.3:
                filtered.append(trend)
        
        return filtered
    
    def extract_game_names(self, trends: List[Dict]) -> List[str]:
        """从趋势中提取可能的游戏名称"""
        game_names = []
        
        for trend in trends:
            query = trend.get('query', '')
            
            # 提取游戏名称的模式
            # "find the brainrot codes" -> "Find The Brainrot"
            # "roblox xxx codes" -> "Xxx"
            
            # 移除常见词
            query = query.replace('roblox', '').replace('codes', '').replace('code', '')
            query = query.replace('new', '').replace('game', '').replace('2024', '')
            
            # 清理并提取
            words = query.split()
            if len(words) >= 2:
                # 取前几个词作为游戏名
                game_name = ' '.join(words[:3]).title().strip()
                if len(game_name) > 3:
                    game_names.append(game_name)
        
        return list(set(game_names))  # 去重
    
    def extract_texts(self, trends: List[Dict]) -> List[str]:
        """从趋势中提取文本"""
        return [trend.get('query', '') for trend in trends if trend.get('query')]




