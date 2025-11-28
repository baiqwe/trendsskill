"""
Rolimons 游戏监控模块
监控 Roblox 游戏的在线人数、增长率等数据
"""
import requests
from bs4 import BeautifulSoup
import re
from typing import List, Dict, Optional
from loguru import logger
from datetime import datetime, timedelta
from ..config import Config


class RolimonsMonitor:
    """Rolimons 游戏数据监控"""
    
    def __init__(self, config: Config):
        self.config = config
        self.platform_config = config.get_platform_config('rolimons')
        self.base_url = "https://www.rolimons.com"
        self.games_url = f"{self.base_url}/games"
        
        # 监控关键词（Brainrot、RNG、Tycoon 等）
        self.keywords = self.platform_config.get('keywords', [
            'brainrot', 'rng', 'tycoon', 'find the', 'obtain', 'simulator'
        ])
        
        # 增长率阈值
        self.min_growth_rate = self.platform_config.get('min_growth_rate', 5.0)  # 500%
        self.min_players = self.platform_config.get('min_players', 100)
    
    def fetch_trending_games(self) -> List[Dict]:
        """
        获取趋势游戏（增长率高的新游戏）
        
        Returns:
            List[Dict]: 包含游戏信息的列表
        """
        try:
            games = self._fetch_games_data()
            trending = self._filter_trending_games(games)
            logger.info(f"从 Rolimons 获取了 {len(trending)} 个趋势游戏")
            return trending
        except Exception as e:
            logger.error(f"Rolimons 监控失败: {e}")
            return []
    
    def _fetch_games_data(self) -> List[Dict]:
        """抓取 Rolimons 游戏数据"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        
        try:
            response = requests.get(self.games_url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            games = []
            
            # Rolimons 游戏数据通常在表格中
            # 需要根据实际页面结构调整选择器
            table = soup.find('table', {'id': 'games_table'}) or soup.find('table')
            
            if table:
                rows = table.find_all('tr')[1:]  # 跳过表头
                
                for row in rows:
                    try:
                        cells = row.find_all('td')
                        if len(cells) < 5:
                            continue
                        
                        # 解析游戏数据（需要根据实际页面结构调整）
                        game_name = cells[0].get_text(strip=True) if cells[0] else ''
                        players_text = cells[1].get_text(strip=True) if len(cells) > 1 else '0'
                        change_text = cells[2].get_text(strip=True) if len(cells) > 2 else '0%'
                        
                        # 提取数字
                        players = self._extract_number(players_text)
                        change_rate = self._extract_percentage(change_text)
                        
                        # 获取游戏链接
                        link = cells[0].find('a')
                        game_url = f"{self.base_url}{link['href']}" if link and link.get('href') else ''
                        
                        # 获取游戏 ID（从 URL 中提取）
                        game_id = self._extract_game_id(game_url)
                        
                        games.append({
                            'name': game_name,
                            'players': players,
                            'change_24h': change_rate,
                            'url': game_url,
                            'game_id': game_id,
                            'platform': 'rolimons'
                        })
                    except Exception as e:
                        logger.debug(f"解析游戏行失败: {e}")
                        continue
            
            # 如果表格解析失败，尝试其他方法
            if not games:
                games = self._parse_alternative_format(soup)
            
            return games
            
        except Exception as e:
            logger.error(f"抓取 Rolimons 失败: {e}")
            return []
    
    def _parse_alternative_format(self, soup: BeautifulSoup) -> List[Dict]:
        """备用解析方法（如果表格格式不同）"""
        games = []
        
        # 尝试查找包含游戏信息的 div 或其他元素
        game_elements = soup.find_all(['div', 'li'], class_=lambda x: x and 'game' in x.lower())
        
        for element in game_elements:
            try:
                name_elem = element.find(['a', 'span', 'div'], class_=lambda x: x and 'name' in x.lower())
                if not name_elem:
                    continue
                
                name = name_elem.get_text(strip=True)
                
                # 查找玩家数和变化率
                players_text = element.get_text()
                players = self._extract_number(players_text)
                change_rate = self._extract_percentage(players_text)
                
                if name and players > 0:
                    games.append({
                        'name': name,
                        'players': players,
                        'change_24h': change_rate,
                        'url': '',
                        'game_id': '',
                        'platform': 'rolimons'
                    })
            except Exception:
                continue
        
        return games
    
    def _filter_trending_games(self, games: List[Dict]) -> List[Dict]:
        """
        过滤出趋势游戏
        条件：
        1. 24小时增长率 > min_growth_rate
        2. 当前在线人数 > min_players
        3. 游戏名包含关键词（可选）
        """
        trending = []
        
        for game in games:
            # 检查增长率
            if game.get('change_24h', 0) < self.min_growth_rate:
                continue
            
            # 检查在线人数
            if game.get('players', 0) < self.min_players:
                continue
            
            # 检查关键词（如果设置了）
            if self.keywords:
                name_lower = game.get('name', '').lower()
                if not any(keyword.lower() in name_lower for keyword in self.keywords):
                    continue
            
            # 计算趋势分数
            growth_score = game.get('change_24h', 0)
            player_score = min(game.get('players', 0) / 10000, 1.0)  # 归一化
            trend_score = growth_score * 0.7 + player_score * 0.3
            
            game['trend_score'] = trend_score
            game['detected_at'] = datetime.now().isoformat()
            
            trending.append(game)
        
        # 按趋势分数排序
        trending.sort(key=lambda x: x.get('trend_score', 0), reverse=True)
        
        return trending
    
    def _extract_number(self, text: str) -> int:
        """从文本中提取数字"""
        if not text:
            return 0
        
        # 移除逗号，提取数字
        numbers = re.findall(r'[\d,]+', text.replace(',', ''))
        if numbers:
            try:
                return int(numbers[0].replace(',', ''))
            except ValueError:
                return 0
        return 0
    
    def _extract_percentage(self, text: str) -> float:
        """从文本中提取百分比（返回倍数，如 5.0 表示 500%）"""
        if not text:
            return 0.0
        
        # 查找百分比
        match = re.search(r'([+-]?[\d.]+)%', text)
        if match:
            try:
                percentage = float(match.group(1))
                return percentage / 100.0  # 转换为倍数
            except ValueError:
                return 0.0
        
        # 如果没有百分比，查找倍数（如 "5x"）
        match = re.search(r'([\d.]+)x', text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                return 0.0
        
        return 0.0
    
    def _extract_game_id(self, url: str) -> str:
        """从 URL 中提取游戏 ID"""
        if not url:
            return ''
        
        match = re.search(r'/game/(\d+)', url)
        if match:
            return match.group(1)
        
        return ''
    
    def extract_texts(self, games: List[Dict]) -> List[str]:
        """从游戏中提取文本（用于关键词分析）"""
        return [game['name'] for game in games if game.get('name')]




