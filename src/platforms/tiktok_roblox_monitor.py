"""
TikTok Roblox 特定监控模块
专门监控 TikTok 上关于 Roblox 的内容
"""
import re
from typing import List, Dict
from loguru import logger
from datetime import datetime
from .tiktok_monitor import TikTokMonitor
from ..config import Config


class TikTokRobloxMonitor(TikTokMonitor):
    """TikTok Roblox 专用监控"""
    
    def __init__(self, config: Config):
        super().__init__(config)
        self.platform_config = config.get_platform_config('tiktok_roblox')
        
        # Roblox 相关搜索关键词
        self.search_keywords = self.platform_config.get('search_keywords', [
            'roblox codes',
            'roblox new game',
            'roblox codes 2024',
            'roblox game codes'
        ])
        
        # 过滤关键词（游戏类型）
        self.game_keywords = self.platform_config.get('game_keywords', [
            'brainrot', 'rng', 'tycoon', 'find the', 'obtain', 'simulator',
            'skibidi', 'sigma', 'alpha', 'omega'
        ])
        
        # 时间过滤（只关注过去24小时）
        self.time_filter = self.platform_config.get('time_filter', 'past_24_hours')
    
    def fetch_roblox_trends(self) -> List[Dict]:
        """
        获取 Roblox 相关趋势
        
        Returns:
            List[Dict]: 包含视频信息的列表
        """
        all_videos = []
        
        for keyword in self.search_keywords:
            try:
                videos = self._search_tiktok(keyword)
                # 过滤 Roblox 相关内容
                roblox_videos = self._filter_roblox_content(videos)
                all_videos.extend(roblox_videos)
                logger.info(f"从 TikTok 搜索 '{keyword}' 获取了 {len(roblox_videos)} 个相关视频")
            except Exception as e:
                logger.error(f"TikTok 搜索 '{keyword}' 失败: {e}")
        
        # 去重和排序
        unique_videos = self._deduplicate_videos(all_videos)
        sorted_videos = sorted(
            unique_videos,
            key=lambda x: x.get('engagement_score', 0),
            reverse=True
        )
        
        return sorted_videos
    
    def _search_tiktok(self, keyword: str) -> List[Dict]:
        """
        搜索 TikTok（使用 Creative Center 或直接搜索）
        注意：TikTok 官方搜索 API 受限，这里使用 Creative Center 的 Hashtag 数据
        """
        # 使用父类的 Hashtag 监控
        hashtags = self.fetch_trending_hashtags()
        
        # 过滤包含关键词的 Hashtag
        relevant_hashtags = [
            h for h in hashtags
            if keyword.lower() in h.get('hashtag', '').lower() or
               keyword.lower() in h.get('title', '').lower()
        ]
        
        # 转换为视频格式
        videos = []
        for hashtag in relevant_hashtags:
            videos.append({
                'title': hashtag.get('hashtag', ''),
                'hashtag': hashtag.get('hashtag', ''),
                'url': hashtag.get('url', ''),
                'platform': 'tiktok_roblox',
                'search_keyword': keyword
            })
        
        return videos
    
    def _filter_roblox_content(self, videos: List[Dict]) -> List[Dict]:
        """过滤出 Roblox 相关内容"""
        roblox_videos = []
        
        for video in videos:
            title = video.get('title', '').lower()
            hashtag = video.get('hashtag', '').lower()
            text = f"{title} {hashtag}"
            
            # 必须包含 "roblox"
            if 'roblox' not in text:
                continue
            
            # 检查是否包含游戏关键词
            has_game_keyword = any(
                keyword.lower() in text
                for keyword in self.game_keywords
            )
            
            # 计算相关性分数
            relevance_score = 0.5  # 基础分（包含 roblox）
            if has_game_keyword:
                relevance_score += 0.3
            
            # 检查是否包含 "codes"
            if 'code' in text:
                relevance_score += 0.2
            
            video['relevance_score'] = relevance_score
            video['has_game_keyword'] = has_game_keyword
            video['detected_at'] = datetime.now().isoformat()
            
            # 只保留分数 >= 0.5 的
            if relevance_score >= 0.5:
                roblox_videos.append(video)
        
        return roblox_videos
    
    def _deduplicate_videos(self, videos: List[Dict]) -> List[Dict]:
        """去重视频"""
        seen = set()
        unique = []
        
        for video in videos:
            # 使用 URL 或标题作为唯一标识
            identifier = video.get('url') or video.get('title', '')
            if identifier and identifier not in seen:
                seen.add(identifier)
                unique.append(video)
        
        return unique
    
    def extract_game_names(self, videos: List[Dict]) -> List[str]:
        """
        从视频中提取可能的游戏名称
        使用简单的模式匹配
        """
        game_names = []
        
        # 游戏名称模式
        patterns = [
            r'find the (\w+(?:\s+\w+)*)',  # "find the brainrot"
            r'(\w+(?:\s+\w+)*)\s+codes',   # "xxx codes"
            r'roblox\s+(\w+(?:\s+\w+)*)',  # "roblox xxx"
        ]
        
        for video in videos:
            text = f"{video.get('title', '')} {video.get('hashtag', '')}".lower()
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    game_name = match.strip()
                    # 过滤掉太短或太通用的词
                    if len(game_name) > 3 and game_name not in ['codes', 'game', 'roblox']:
                        game_names.append(game_name.title())
        
        return list(set(game_names))  # 去重
    
    def extract_texts(self, videos: List[Dict]) -> List[str]:
        """从视频中提取文本"""
        texts = []
        for video in videos:
            title = video.get('title', '')
            hashtag = video.get('hashtag', '')
            if title or hashtag:
                texts.append(f"{title} {hashtag}".strip())
        return texts




