"""
梗雷达系统主模块
整合所有监控平台，检测和分类新梗
"""
from typing import List, Dict
from datetime import datetime, timedelta
from loguru import logger
import json
from pathlib import Path
from collections import defaultdict

from .config import Config
from .meme_detector import MemeDetector
from .llm_meme_classifier import LLMMemeClassifier
from .platforms import (
    RedditMonitor, YouTubeMonitor, TikTokMonitor, TwitterMonitor,
    RolimonsMonitor, TikTokRobloxMonitor, GoogleTrendsMonitor
)
from .platforms.knowyourmeme_monitor import KnowYourMemeMonitor


class MemeRadar:
    """梗雷达系统"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = Config(config_path)
        self.setup_logging()
        
        # 初始化检测器
        self.meme_detector = MemeDetector()
        
        # 初始化 LLM 分类器（如果配置了 API key）
        llm_config = self.config.get('llm', {})
        self.llm_classifier = LLMMemeClassifier(
            api_key=llm_config.get('api_key'),
            provider=llm_config.get('provider', 'openai')
        )
        
        # 初始化监控器
        self.monitors = {}
        
        # 基础平台
        if self.config.is_platform_enabled('reddit'):
            self.monitors['reddit'] = RedditMonitor(self.config)
        if self.config.is_platform_enabled('youtube'):
            self.monitors['youtube'] = YouTubeMonitor(self.config)
        if self.config.is_platform_enabled('tiktok'):
            self.monitors['tiktok'] = TikTokMonitor(self.config)
        if self.config.is_platform_enabled('twitter'):
            self.monitors['twitter'] = TwitterMonitor(self.config)
        
        # Roblox 相关
        if self.config.is_platform_enabled('rolimons'):
            self.monitors['rolimons'] = RolimonsMonitor(self.config)
        if self.config.is_platform_enabled('tiktok_roblox'):
            self.monitors['tiktok_roblox'] = TikTokRobloxMonitor(self.config)
        if self.config.is_platform_enabled('google_trends'):
            self.monitors['google_trends'] = GoogleTrendsMonitor(self.config)
        
        # 新平台
        if self.config.is_platform_enabled('knowyourmeme'):
            self.monitors['knowyourmeme'] = KnowYourMemeMonitor(self.config)
        
        # 数据存储
        self.data_dir = Path(self.config.get('storage.data_dir', './data'))
        self.data_dir.mkdir(exist_ok=True)
        self.memes_file = self.data_dir / 'meme_radar.json'
    
    def setup_logging(self):
        """设置日志"""
        log_config = self.config.get('logging', {})
        log_level = log_config.get('level', 'INFO')
        log_file = log_config.get('file', './logs/meme_radar.log')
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
        运行一次完整的梗雷达扫描
        
        Returns:
            Dict: 包含检测到的新梗
        """
        logger.info("=" * 50)
        logger.info("启动梗雷达系统")
        logger.info("=" * 50)
        
        all_texts = []
        all_posts = []
        platform_stats = {}
        
        # 1. 从各个平台抓取数据
        for platform_name, monitor in self.monitors.items():
            try:
                logger.info(f"正在监控 {platform_name}...")
                
                if hasattr(monitor, 'fetch_trending_posts'):
                    posts = monitor.fetch_trending_posts()
                elif hasattr(monitor, 'fetch_trending_games'):
                    posts = monitor.fetch_trending_games()
                elif hasattr(monitor, 'fetch_roblox_trends'):
                    posts = monitor.fetch_roblox_trends()
                elif hasattr(monitor, 'fetch_rising_queries'):
                    posts = monitor.fetch_rising_queries()
                elif hasattr(monitor, 'fetch_new_entries'):
                    posts = monitor.fetch_new_entries()
                else:
                    continue
                
                texts = monitor.extract_texts(posts)
                all_texts.extend(texts)
                all_posts.extend(posts)
                platform_stats[platform_name] = len(posts)
                
                logger.info(f"{platform_name} 获取了 {len(posts)} 条数据，{len(texts)} 条文本")
            except Exception as e:
                logger.error(f"{platform_name} 监控失败: {e}")
                platform_stats[platform_name] = 0
        
        if not all_texts:
            logger.warning("未获取到任何数据，可能原因：")
            logger.warning("  1. 平台未配置 API key（YouTube, TikTok, Twitter）")
            logger.warning("  2. 网络问题或平台限制")
            logger.warning("  3. 平台暂时没有新内容")
            
            # 即使没有数据，也保存空结果（用于 Web 界面）
            result = {
                'memes': [],
                'stats': platform_stats,
                'total_texts': 0,
                'total_posts': 0,
                'timestamp': datetime.now().isoformat()
            }
            self.save_results(result)
            
            return result
        
        # 2. 提取新词
        logger.info("提取新词...")
        new_terms = self.meme_detector.extract_new_terms(all_texts, min_occurrences=2)
        logger.info(f"提取了 {len(new_terms)} 个潜在新词")
        
        # 3. 检测 meme 模式
        logger.info("检测 meme 模式...")
        detected_memes = []
        
        for term_data in new_terms:
            term = term_data['term']
            
            # 检测模式
            patterns = self.meme_detector.detect_meme_patterns(term)
            
            # 计算病毒传播分数
            platforms = list(set([post.get('platform', 'unknown') for post in all_posts]))
            virality_score = self.meme_detector.calculate_virality_score(
                occurrences=term_data['occurrences'],
                time_span_hours=24,
                platforms=platforms,
                growth_rate=term_data.get('growth_rate', 0.0)
            )
            
            # LLM 分类
            llm_result = self.llm_classifier.classify_with_llm(term, {
                'occurrences': term_data['occurrences'],
                'platforms': platforms,
            })
            
            # 构建 meme 数据
            meme_data = {
                'term': term,
                'type': term_data['type'],
                'occurrences': term_data['occurrences'],
                'patterns': patterns,
                'virality_score': virality_score,
                'category': llm_result.get('category', 'unknown'),
                'is_meme': llm_result.get('is_meme', False),
                'confidence': llm_result.get('confidence', 0.0),
                'description': llm_result.get('description', ''),
                'language_breakout': llm_result.get('language_breakout', False),
                'virality_potential': llm_result.get('virality_potential', 'medium'),
                'platforms': platforms,
                'detected_at': datetime.now().isoformat(),
            }
            
            # 降低阈值，显示更多潜在新词
            # 只要满足以下任一条件就显示：
            # 1. LLM 判断是 meme
            # 2. 病毒传播分数 > 0.1（降低阈值）
            # 3. 检测到 meme 模式（后缀、AI 相关等）
            # 4. 出现次数 >= 2
            has_patterns = bool(patterns.get('suffixes') or patterns.get('ai_related') or patterns.get('meme_indicators'))
            
            if meme_data['is_meme'] or virality_score > 0.1 or has_patterns or term_data['occurrences'] >= 2:
                detected_memes.append(meme_data)
        
        # 4. 排序和过滤
        detected_memes.sort(key=lambda x: x['virality_score'], reverse=True)
        
        # 5. 保存结果
        result = {
            'memes': detected_memes,
            'stats': platform_stats,
            'total_texts': len(all_texts),
            'total_posts': len(all_posts),
            'timestamp': datetime.now().isoformat()
        }
        
        self.save_memes(detected_memes)
        self.save_results(result)
        
        logger.info("=" * 50)
        logger.info(f"检测完成，发现 {len(detected_memes)} 个潜在新梗")
        logger.info("=" * 50)
        
        return result
    
    def save_memes(self, memes: List[Dict]):
        """保存 meme 数据"""
        try:
            # 读取现有数据
            existing_memes = {}
            if self.memes_file.exists():
                with open(self.memes_file, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
                    existing_memes = {m['term']: m for m in existing_data.get('memes', [])}
            
            # 更新或添加新 meme
            for meme in memes:
                term = meme['term']
                if term in existing_memes:
                    # 更新现有 meme
                    existing = existing_memes[term]
                    existing['virality_score'] = max(
                        existing.get('virality_score', 0),
                        meme.get('virality_score', 0)
                    )
                    existing['occurrences'] = max(
                        existing.get('occurrences', 0),
                        meme.get('occurrences', 0)
                    )
                    existing['last_updated'] = datetime.now().isoformat()
                else:
                    # 新 meme
                    meme['last_updated'] = datetime.now().isoformat()
                    existing_memes[term] = meme
            
            # 保存
            data = {
                'memes': list(existing_memes.values()),
                'last_updated': datetime.now().isoformat()
            }
            
            with open(self.memes_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Meme 数据已保存到 {self.memes_file}")
            
        except Exception as e:
            logger.error(f"保存 meme 数据失败: {e}")
    
    def save_results(self, result: Dict):
        """保存完整结果"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = self.data_dir / f"meme_radar_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            logger.info(f"结果已保存到 {filename}")
        except Exception as e:
            logger.error(f"保存结果失败: {e}")
        
        # 同时保存到 meme_radar.json（用于 Web 界面）
        try:
            main_file = self.data_dir / 'meme_radar.json'
            result['last_updated'] = datetime.now().isoformat()
            with open(main_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            logger.info(f"主数据文件已保存到 {main_file}")
        except Exception as e:
            logger.error(f"保存主数据文件失败: {e}")
    
    def get_daily_meme_chart(self) -> List[Dict]:
        """获取每日新梗榜单"""
        if not self.memes_file.exists():
            return []
        
        try:
            with open(self.memes_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                memes = data.get('memes', [])
            
            # 过滤今天的新梗
            today = datetime.now().date()
            today_memes = [
                meme for meme in memes
                if datetime.fromisoformat(meme.get('detected_at', '')).date() == today
            ]
            
            # 按病毒传播分数排序
            today_memes.sort(key=lambda x: x.get('virality_score', 0), reverse=True)
            
            return today_memes[:50]  # 返回前50个
        
        except Exception as e:
            logger.error(f"获取每日榜单失败: {e}")
            return []


