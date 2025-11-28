"""
Twitter/X监控模块
由于Twitter API收费，使用第三方聚合网站Trends24.in
"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict
from loguru import logger
from ..config import Config


class TwitterMonitor:
    """Twitter热词监控"""
    
    def __init__(self, config: Config):
        self.config = config
        self.platform_config = config.get_platform_config('twitter')
        self.trends24_url = self.platform_config.get(
            'trends24_url',
            'https://trends24.in/united-states/'
        )
        self.api_config = self.platform_config.get('api', {})
        self.bearer_token = self.api_config.get('bearer_token')
    
    def fetch_trending_topics(self) -> List[Dict]:
        """
        获取热门话题
        
        Returns:
            List[Dict]: 包含topic, url, platform等信息的列表
        """
        topics = []
        
        # 方法1: 使用Trends24.in（推荐，免费）
        try:
            trends24_topics = self._fetch_via_trends24()
            topics.extend(trends24_topics)
            logger.info(f"从Trends24.in获取了 {len(trends24_topics)} 个Twitter趋势")
        except Exception as e:
            logger.error(f"Trends24.in获取失败: {e}")
        
        # 方法2: 使用Twitter API（如果配置了Bearer Token）
        if self.bearer_token:
            try:
                api_topics = self._fetch_via_api()
                topics.extend(api_topics)
                logger.info(f"通过Twitter API获取了 {len(api_topics)} 个趋势")
            except Exception as e:
                logger.error(f"Twitter API获取失败: {e}")
        
        return topics
    
    def _fetch_via_trends24(self) -> List[Dict]:
        """
        从Trends24.in抓取Twitter趋势
        这个网站每小时更新各地的Twitter趋势
        """
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        
        try:
            response = requests.get(self.trends24_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            topics = []
            
            # Trends24.in的趋势通常在ol.trend-card__trend-list或类似的选择器中
            # 需要根据实际页面结构调整选择器
            trend_elements = soup.find_all(['li', 'div'], class_=lambda x: x and 'trend' in x.lower())
            
            if not trend_elements:
                # 备用选择器：查找包含#或@的文本
                trend_elements = soup.find_all(text=lambda t: t and ('#' in t or '@' in t))
            
            seen_topics = set()
            for element in trend_elements[:30]:  # 限制数量
                try:
                    if hasattr(element, 'text'):
                        text = element.text.strip()
                    else:
                        text = str(element).strip()
                    
                    if text and len(text) > 1 and text not in seen_topics:
                        seen_topics.add(text)
                        # 清理文本（移除多余空格和特殊字符）
                        text = ' '.join(text.split())
                        topics.append({
                            'topic': text,
                            'title': text,  # 用于统一接口
                            'url': f"https://twitter.com/search?q={text.replace(' ', '%20')}",
                            'platform': 'twitter'
                        })
                except Exception as e:
                    logger.debug(f"解析趋势元素失败: {e}")
                    continue
            
            return topics
            
        except Exception as e:
            logger.error(f"抓取Trends24.in失败: {e}")
            return []
    
    def _fetch_via_api(self) -> List[Dict]:
        """
        使用Twitter API v2获取趋势（需要Bearer Token，付费）
        """
        if not self.bearer_token:
            return []
        
        headers = {
            'Authorization': f'Bearer {self.bearer_token}'
        }
        
        # Twitter API v2趋势端点（需要特定权限）
        # 注意：这个端点可能需要付费访问
        url = 'https://api.twitter.com/1.1/trends/place.json'
        params = {
            'id': 1  # 1 = 全球，23424977 = 美国
        }
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            topics = []
            
            if isinstance(data, list) and len(data) > 0:
                trends = data[0].get('trends', [])
                for trend in trends[:20]:
                    topics.append({
                        'topic': trend.get('name', ''),
                        'title': trend.get('name', ''),
                        'url': trend.get('url', ''),
                        'tweet_volume': trend.get('tweet_volume', 0),
                        'platform': 'twitter'
                    })
            
            return topics
            
        except Exception as e:
            logger.error(f"Twitter API调用失败: {e}")
            return []
    
    def extract_texts(self, topics: List[Dict]) -> List[str]:
        """从话题中提取文本"""
        return [item.get('topic', item.get('title', '')) for item in topics]




