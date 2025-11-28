"""
Reddit监控模块
支持两种方式：
1. 使用官方PRAW API（需要API密钥）
2. 使用.json接口（无需密钥，推荐）
"""
import requests
import praw
from typing import List, Dict
from loguru import logger
from ..config import Config


class RedditMonitor:
    """Reddit热词监控"""
    
    def __init__(self, config: Config):
        self.config = config
        self.platform_config = config.get_platform_config('reddit')
        self.use_json_api = self.platform_config.get('use_json_api', True)
        
        # 初始化PRAW（如果使用API）
        self.reddit = None
        if not self.use_json_api:
            api_config = self.platform_config.get('api', {})
            if api_config.get('client_id') and api_config.get('client_secret'):
                self.reddit = praw.Reddit(
                    client_id=api_config['client_id'],
                    client_secret=api_config['client_secret'],
                    user_agent=api_config.get('user_agent', 'TrendMonitor/1.0')
                )
    
    def fetch_trending_posts(self) -> List[Dict]:
        """
        获取热门帖子
        
        Returns:
            List[Dict]: 包含title, subreddit, score, url等信息的列表
        """
        subreddits = self.platform_config.get('subreddits', ['popular'])
        limit = self.platform_config.get('top_posts_limit', 20)
        time_filter = self.platform_config.get('time_filter', 'day')
        
        all_posts = []
        
        for subreddit_name in subreddits:
            try:
                if self.use_json_api:
                    posts = self._fetch_via_json(subreddit_name, limit, time_filter)
                else:
                    posts = self._fetch_via_api(subreddit_name, limit, time_filter)
                
                all_posts.extend(posts)
                logger.info(f"从 r/{subreddit_name} 获取了 {len(posts)} 条热门帖子")
            except Exception as e:
                logger.error(f"获取 r/{subreddit_name} 数据失败: {e}")
        
        return all_posts
    
    def _fetch_via_json(self, subreddit: str, limit: int, time_filter: str) -> List[Dict]:
        """
        使用.json接口获取数据（无需API密钥）
        任何Reddit URL后面加.json即可获取JSON数据
        """
        url = f"https://www.reddit.com/r/{subreddit}/top.json"
        params = {
            't': time_filter,
            'limit': limit
        }
        headers = {
            'User-Agent': 'TrendMonitor/1.0 (by /u/trendmonitor)'
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        posts = []
        
        for child in data.get('data', {}).get('children', []):
            post_data = child.get('data', {})
            posts.append({
                'title': post_data.get('title', ''),
                'subreddit': post_data.get('subreddit', subreddit),
                'score': post_data.get('score', 0),
                'url': f"https://reddit.com{post_data.get('permalink', '')}",
                'created_utc': post_data.get('created_utc', 0),
                'num_comments': post_data.get('num_comments', 0),
                'platform': 'reddit'
            })
        
        return posts
    
    def _fetch_via_api(self, subreddit: str, limit: int, time_filter: str) -> List[Dict]:
        """
        使用PRAW API获取数据（需要API密钥）
        """
        if not self.reddit:
            raise ValueError("Reddit API未配置，请设置client_id和client_secret")
        
        subreddit_obj = self.reddit.subreddit(subreddit)
        posts = []
        
        # 根据时间筛选获取热门帖子
        if time_filter == 'day':
            submissions = subreddit_obj.top(time_filter='day', limit=limit)
        elif time_filter == 'hour':
            submissions = subreddit_obj.top(time_filter='hour', limit=limit)
        else:
            submissions = subreddit_obj.top(time_filter=time_filter, limit=limit)
        
        for submission in submissions:
            posts.append({
                'title': submission.title,
                'subreddit': submission.subreddit.display_name,
                'score': submission.score,
                'url': f"https://reddit.com{submission.permalink}",
                'created_utc': submission.created_utc,
                'num_comments': submission.num_comments,
                'platform': 'reddit'
            })
        
        return posts
    
    def extract_texts(self, posts: List[Dict]) -> List[str]:
        """从帖子中提取文本（主要是标题）"""
        return [post['title'] for post in posts]




