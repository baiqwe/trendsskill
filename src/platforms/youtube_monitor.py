"""
YouTube监控模块
支持两种方式：
1. 使用YouTube Data API v3（需要API密钥）
2. 使用pytrends监控YouTube搜索趋势
"""
from typing import List, Dict
from loguru import logger
from googleapiclient.discovery import build
from pytrends.request import TrendReq
from ..config import Config


class YouTubeMonitor:
    """YouTube热词监控"""
    
    def __init__(self, config: Config):
        self.config = config
        self.platform_config = config.get_platform_config('youtube')
        self.api_key = self.platform_config.get('api_key')
        
        # 初始化YouTube API客户端
        self.youtube = None
        if self.api_key:
            try:
                self.youtube = build('youtube', 'v3', developerKey=self.api_key)
            except Exception as e:
                logger.warning(f"YouTube API初始化失败: {e}")
        
        # 初始化pytrends
        self.pytrends = TrendReq(hl='en-US', tz=360)
    
    def fetch_trending_videos(self) -> List[Dict]:
        """
        获取热门视频
        
        Returns:
            List[Dict]: 包含title, channel, view_count, url等信息的列表
        """
        videos = []
        
        # 方法1: 使用YouTube Data API
        if self.youtube:
            try:
                api_videos = self._fetch_via_api()
                videos.extend(api_videos)
                logger.info(f"通过YouTube API获取了 {len(api_videos)} 个热门视频")
            except Exception as e:
                logger.error(f"YouTube API获取失败: {e}")
        
        # 方法2: 使用pytrends获取搜索趋势
        try:
            trend_videos = self._fetch_via_trends()
            videos.extend(trend_videos)
            logger.info(f"通过Google Trends获取了 {len(trend_videos)} 个趋势")
        except Exception as e:
            logger.error(f"Google Trends获取失败: {e}")
        
        return videos
    
    def _fetch_via_api(self) -> List[Dict]:
        """使用YouTube Data API v3获取热门视频"""
        if not self.youtube:
            return []
        
        region_code = self.platform_config.get('region_code', 'US')
        max_results = self.platform_config.get('max_results', 25)
        category_ids = self.platform_config.get('category_ids', [])
        
        request = self.youtube.videos().list(
            part='snippet,statistics',
            chart='mostPopular',
            regionCode=region_code,
            maxResults=max_results,
            videoCategoryId=category_ids[0] if category_ids else None
        )
        
        response = request.execute()
        videos = []
        
        for item in response.get('items', []):
            snippet = item.get('snippet', {})
            stats = item.get('statistics', {})
            
            videos.append({
                'title': snippet.get('title', ''),
                'channel': snippet.get('channelTitle', ''),
                'view_count': int(stats.get('viewCount', 0)),
                'url': f"https://www.youtube.com/watch?v={item.get('id')}",
                'published_at': snippet.get('publishedAt', ''),
                'platform': 'youtube'
            })
        
        return videos
    
    def _fetch_via_trends(self) -> List[Dict]:
        """
        使用pytrends获取YouTube搜索趋势
        注意：这个方法返回的是搜索关键词，不是具体视频
        """
        try:
            # 获取实时热搜
            trending_searches = self.pytrends.trending_searches(pn='united_states')
            
            videos = []
            for keyword in trending_searches[0].head(20):  # 取前20个
                videos.append({
                    'title': str(keyword),  # 这是搜索关键词，不是视频标题
                    'channel': 'Google Trends',
                    'view_count': 0,
                    'url': f"https://trends.google.com/trends/explore?q={keyword}",
                    'published_at': '',
                    'platform': 'youtube_trends'
                })
            
            return videos
        except Exception as e:
            logger.error(f"pytrends获取失败: {e}")
            return []
    
    def extract_texts(self, videos: List[Dict]) -> List[str]:
        """从视频中提取文本（主要是标题）"""
        return [video['title'] for video in videos]




