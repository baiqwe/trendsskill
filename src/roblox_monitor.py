"""
Roblox 游戏监控主模块
整合 Rolimons、TikTok、Google Trends 的数据
"""
from typing import List, Dict
from datetime import datetime
from loguru import logger
import json
from pathlib import Path

from .config import Config
from .platforms import RolimonsMonitor, TikTokRobloxMonitor, GoogleTrendsMonitor
from .nlp import KeywordExtractor
from .filters import KeywordFilter


class RobloxGameMonitor:
    """Roblox 游戏监控主类"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = Config(config_path)
        self.setup_logging()
        
        # 初始化监控器
        self.monitors = {}
        if self.config.is_platform_enabled('rolimons'):
            self.monitors['rolimons'] = RolimonsMonitor(self.config)
        if self.config.is_platform_enabled('tiktok_roblox'):
            self.monitors['tiktok_roblox'] = TikTokRobloxMonitor(self.config)
        if self.config.is_platform_enabled('google_trends'):
            self.monitors['google_trends'] = GoogleTrendsMonitor(self.config)
        
        # NLP 和过滤
        self.keyword_extractor = KeywordExtractor(self.config)
        self.keyword_filter = KeywordFilter(self.config)
        
        # 数据存储
        self.data_dir = Path(self.config.get('storage.data_dir', './data'))
        self.data_dir.mkdir(exist_ok=True)
        self.games_file = self.data_dir / 'roblox_games.json'
    
    def setup_logging(self):
        """设置日志"""
        from loguru import logger
        log_config = self.config.get('logging', {})
        log_level = log_config.get('level', 'INFO')
        log_file = log_config.get('file', './logs/roblox_monitor.log')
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
            Dict: 包含游戏、趋势等的结果
        """
        logger.info("=" * 50)
        logger.info("开始 Roblox 游戏监控")
        logger.info("=" * 50)
        
        all_games = []
        all_trends = []
        platform_stats = {}
        
        # 1. 从各个平台抓取数据
        for platform_name, monitor in self.monitors.items():
            try:
                logger.info(f"正在监控 {platform_name}...")
                
                if platform_name == 'rolimons':
                    games = monitor.fetch_trending_games()
                    all_games.extend(games)
                    platform_stats[platform_name] = len(games)
                
                elif platform_name == 'tiktok_roblox':
                    videos = monitor.fetch_roblox_trends()
                    # 从视频中提取游戏名
                    game_names = monitor.extract_game_names(videos)
                    all_trends.extend(videos)
                    platform_stats[platform_name] = len(videos)
                
                elif platform_name == 'google_trends':
                    trends = monitor.fetch_rising_queries()
                    game_names = monitor.extract_game_names(trends)
                    all_trends.extend(trends)
                    platform_stats[platform_name] = len(trends)
                
                logger.info(f"{platform_name} 获取了数据")
                
            except Exception as e:
                logger.error(f"{platform_name} 监控失败: {e}")
                platform_stats[platform_name] = 0
        
        # 2. 合并和去重游戏
        detected_games = self._merge_games(all_games, all_trends)
        
        # 3. 保存结果
        result = {
            'games': detected_games,
            'trends': all_trends[:50],  # 只保留前50个趋势
            'stats': platform_stats,
            'total_games': len(detected_games),
            'timestamp': datetime.now().isoformat()
        }
        
        self.save_games(detected_games)
        self.save_results(result)
        
        logger.info("=" * 50)
        logger.info(f"监控完成，发现 {len(detected_games)} 个潜在游戏")
        logger.info("=" * 50)
        
        return result
    
    def _merge_games(self, games: List[Dict], trends: List[Dict]) -> List[Dict]:
        """合并和去重游戏数据"""
        game_map = {}
        
        # 从 Rolimons 游戏数据
        for game in games:
            name = game.get('name', '').strip()
            if not name:
                continue
            
            if name not in game_map:
                game_map[name] = {
                    'name': name,
                    'slug': self._generate_slug(name),
                    'sources': [],
                    'trend_score': 0,
                    'players': 0,
                    'change_24h': 0,
                    'urls': [],
                    'detected_at': datetime.now().isoformat()
                }
            
            game_map[name]['sources'].append('rolimons')
            game_map[name]['trend_score'] = max(
                game_map[name]['trend_score'],
                game.get('trend_score', 0)
            )
            game_map[name]['players'] = max(
                game_map[name]['players'],
                game.get('players', 0)
            )
            game_map[name]['change_24h'] = max(
                game_map[name]['change_24h'],
                game.get('change_24h', 0)
            )
            if game.get('url'):
                game_map[name]['urls'].append(game['url'])
        
        # 从趋势中提取游戏名
        for trend in trends:
            # 尝试从趋势中提取游戏名
            query = trend.get('query', '') or trend.get('title', '')
            if not query:
                continue
            
            # 简单的游戏名提取
            game_name = self._extract_game_name_from_text(query)
            if game_name and len(game_name) > 3:
                if game_name not in game_map:
                    game_map[game_name] = {
                        'name': game_name,
                        'slug': self._generate_slug(game_name),
                        'sources': [],
                        'trend_score': 0,
                        'players': 0,
                        'change_24h': 0,
                        'urls': [],
                        'detected_at': datetime.now().isoformat()
                    }
                
                platform = trend.get('platform', 'unknown')
                if platform not in game_map[game_name]['sources']:
                    game_map[game_name]['sources'].append(platform)
                
                # 更新趋势分数
                trend_score = trend.get('growth_score', 0) or trend.get('relevance_score', 0)
                game_map[game_name]['trend_score'] = max(
                    game_map[game_name]['trend_score'],
                    trend_score
                )
                
                if trend.get('url'):
                    game_map[game_name]['urls'].append(trend['url'])
        
        # 转换为列表并排序
        games_list = list(game_map.values())
        games_list.sort(key=lambda x: x['trend_score'], reverse=True)
        
        return games_list
    
    def _extract_game_name_from_text(self, text: str) -> str:
        """从文本中提取游戏名"""
        if not text:
            return ''
        
        # 移除常见词
        text = text.lower()
        text = text.replace('roblox', '').replace('codes', '').replace('code', '')
        text = text.replace('new', '').replace('game', '').replace('2024', '')
        text = text.replace('find the', '').replace('obtain', '')
        
        # 清理并提取
        words = text.split()
        if len(words) >= 1:
            # 取前几个词
            game_name = ' '.join(words[:3]).title().strip()
            return game_name
        
        return ''
    
    def _generate_slug(self, name: str) -> str:
        """生成 URL slug"""
        import re
        slug = re.sub(r'[^\w\s-]', '', name.lower())
        slug = re.sub(r'[-\s]+', '-', slug)
        return slug.strip('-')
    
    def save_games(self, games: List[Dict]):
        """保存游戏数据到 JSON 文件（用于 Next.js）"""
        try:
            # 读取现有数据
            existing_games = {}
            if self.games_file.exists():
                with open(self.games_file, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
                    existing_games = {g['slug']: g for g in existing_data.get('games', [])}
            
            # 更新或添加新游戏
            for game in games:
                slug = game['slug']
                if slug in existing_games:
                    # 更新现有游戏
                    existing = existing_games[slug]
                    # 合并数据
                    existing['trend_score'] = max(
                        existing.get('trend_score', 0),
                        game.get('trend_score', 0)
                    )
                    existing['last_updated'] = datetime.now().isoformat()
                    # 合并来源
                    for source in game.get('sources', []):
                        if source not in existing.get('sources', []):
                            existing.setdefault('sources', []).append(source)
                else:
                    # 新游戏
                    game['last_updated'] = datetime.now().isoformat()
                    existing_games[slug] = game
            
            # 保存
            data = {
                'games': list(existing_games.values()),
                'last_updated': datetime.now().isoformat()
            }
            
            with open(self.games_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"游戏数据已保存到 {self.games_file}")
            
        except Exception as e:
            logger.error(f"保存游戏数据失败: {e}")
    
    def save_results(self, result: Dict):
        """保存完整结果"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = self.data_dir / f"roblox_monitor_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            logger.info(f"结果已保存到 {filename}")
        except Exception as e:
            logger.error(f"保存结果失败: {e}")
    
    def get_games(self) -> List[Dict]:
        """获取已保存的游戏列表"""
        if not self.games_file.exists():
            return []
        
        try:
            with open(self.games_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('games', [])
        except Exception as e:
            logger.error(f"读取游戏数据失败: {e}")
            return []




