"""
主监控模块
整合所有平台和功能
"""
from typing import List, Dict, Tuple
from datetime import datetime
from loguru import logger
import json
from pathlib import Path

from .config import Config
from .platforms import RedditMonitor, YouTubeMonitor, TikTokMonitor, TwitterMonitor
from .nlp import KeywordExtractor
from .filters import KeywordFilter
from .notifications import (
    TelegramNotifier, DiscordNotifier, FeishuNotifier, DingtalkNotifier
)


class TrendMonitor:
    """新词监控主类"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = Config(config_path)
        self.setup_logging()
        
        # 初始化平台监控器
        self.monitors = {}
        if self.config.is_platform_enabled('reddit'):
            self.monitors['reddit'] = RedditMonitor(self.config)
        if self.config.is_platform_enabled('youtube'):
            self.monitors['youtube'] = YouTubeMonitor(self.config)
        if self.config.is_platform_enabled('tiktok'):
            self.monitors['tiktok'] = TikTokMonitor(self.config)
        if self.config.is_platform_enabled('twitter'):
            self.monitors['twitter'] = TwitterMonitor(self.config)
        
        # 初始化NLP和过滤器
        self.keyword_extractor = KeywordExtractor(self.config)
        self.keyword_filter = KeywordFilter(self.config)
        
        # 初始化通知器
        self.notifiers = []
        if self.config.get('notifications.telegram.enabled'):
            self.notifiers.append(TelegramNotifier(self.config))
        if self.config.get('notifications.discord.enabled'):
            self.notifiers.append(DiscordNotifier(self.config))
        if self.config.get('notifications.feishu.enabled'):
            self.notifiers.append(FeishuNotifier(self.config))
        if self.config.get('notifications.dingtalk.enabled'):
            self.notifiers.append(DingtalkNotifier(self.config))
        
        # 数据存储
        self.data_dir = Path(self.config.get('storage.data_dir', './data'))
        self.data_dir.mkdir(exist_ok=True)
    
    def setup_logging(self):
        """设置日志"""
        log_config = self.config.get('logging', {})
        log_level = log_config.get('level', 'INFO')
        log_file = log_config.get('file', './logs/trend_monitor.log')
        
        # 创建日志目录
        Path(log_file).parent.mkdir(exist_ok=True)
        
        logger.add(
            log_file,
            level=log_level,
            rotation=log_config.get('max_size', '10MB'),
            retention=log_config.get('backup_count', 5),
            encoding='utf-8'
        )
    
    def run(self) -> Dict:
        """
        运行一次完整的监控流程
        
        Returns:
            Dict: 包含关键词、统计数据等的结果
        """
        logger.info("=" * 50)
        logger.info("开始新词监控")
        logger.info("=" * 50)
        
        all_texts = []
        all_posts = []
        platform_stats = {}
        
        # 1. 从各个平台抓取数据
        for platform_name, monitor in self.monitors.items():
            try:
                logger.info(f"正在监控 {platform_name}...")
                posts = monitor.fetch_trending_posts()
                texts = monitor.extract_texts(posts)
                
                all_texts.extend(texts)
                all_posts.extend(posts)
                platform_stats[platform_name] = len(posts)
                
                logger.info(f"{platform_name} 获取了 {len(posts)} 条数据，{len(texts)} 条文本")
            except Exception as e:
                logger.error(f"{platform_name} 监控失败: {e}")
                platform_stats[platform_name] = 0
        
        if not all_texts:
            logger.warning("未获取到任何数据")
            return {
                'keywords': [],
                'stats': platform_stats,
                'timestamp': datetime.now().isoformat()
            }
        
        # 2. NLP关键词提取
        logger.info("开始提取关键词...")
        keywords = self.keyword_extractor.extract_keywords(all_texts)
        logger.info(f"提取了 {len(keywords)} 个候选关键词")
        
        # 3. 过滤关键词
        logger.info("开始过滤关键词...")
        filtered_keywords = self.keyword_filter.filter_keywords(keywords, all_texts)
        filtered_keywords = self.keyword_filter.deduplicate_keywords(filtered_keywords)
        logger.info(f"过滤后剩余 {len(filtered_keywords)} 个关键词")
        
        # 4. 保存结果
        result = {
            'keywords': filtered_keywords,
            'stats': platform_stats,
            'total_posts': len(all_posts),
            'total_texts': len(all_texts),
            'timestamp': datetime.now().isoformat()
        }
        
        self.save_results(result)
        
        # 5. 发送通知
        if filtered_keywords and self.notifiers:
            logger.info("发送通知...")
            for notifier in self.notifiers:
                try:
                    notifier.send_keywords(filtered_keywords)
                except Exception as e:
                    logger.error(f"通知发送失败: {e}")
        
        logger.info("=" * 50)
        logger.info("监控完成")
        logger.info("=" * 50)
        
        return result
    
    def save_results(self, result: Dict):
        """保存结果到文件"""
        if not self.config.get('storage.save_history', True):
            return
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = self.data_dir / f"trends_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            logger.info(f"结果已保存到 {filename}")
        except Exception as e:
            logger.error(f"保存结果失败: {e}")
    
    def get_top_keywords(self, n: int = 10) -> List[Tuple[str, float]]:
        """
        获取Top N关键词（从最新结果中）
        
        Args:
            n: 返回的关键词数量
            
        Returns:
            Top N关键词列表
        """
        # 查找最新的结果文件
        result_files = sorted(self.data_dir.glob("trends_*.json"), reverse=True)
        if not result_files:
            return []
        
        try:
            with open(result_files[0], 'r', encoding='utf-8') as f:
                result = json.load(f)
            return result.get('keywords', [])[:n]
        except Exception as e:
            logger.error(f"读取结果失败: {e}")
            return []




