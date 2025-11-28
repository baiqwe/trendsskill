"""
Google Trends 每日自动选品机器人
基于词根抓取飙升关键词，AI 分析后推送到飞书多维表格
"""
import time
import random
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from loguru import logger
from pytrends.request import TrendReq
from collections import defaultdict

from .config import Config
from .ai_analyzer import AIAnalyzer
from .feishu_base import FeishuBase
from .notifications.feishu_notifier import FeishuNotifier


class NicheHunter:
    """选品机器人"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = Config(config_path)
        self.setup_logging()
        
        # 初始化组件
        self.pytrends = TrendReq(
            hl=self.config.get('niche_hunter.hl', 'en-US'),
            tz=self.config.get('niche_hunter.tz', 360)
        )
        
        # AI 分析器
        ai_config = self.config.get('niche_hunter.ai', {})
        self.ai_analyzer = AIAnalyzer(
            provider=ai_config.get('provider', 'openai'),
            api_key=ai_config.get('api_key')
        )
        
        # 飞书多维表格（如果配置了）
        feishu_config = self.config.get('niche_hunter.feishu', {})
        self.feishu_base = None
        if feishu_config.get('app_id') and feishu_config.get('app_secret'):
            try:
                self.feishu_base = FeishuBase(
                    app_id=feishu_config.get('app_id'),
                    app_secret=feishu_config.get('app_secret'),
                    base_token=feishu_config.get('base_token', ''),
                    config_table_id=feishu_config.get('config_table_id', ''),
                    opportunities_table_id=feishu_config.get('opportunities_table_id', '')
                )
            except Exception as e:
                logger.warning(f"飞书多维表格初始化失败: {e}")
                self.feishu_base = None
        
        # 飞书通知
        self.feishu_notifier = FeishuNotifier(self.config)
        
        # 配置
        self.delay_min = self.config.get('niche_hunter.delay_min', 10)
        self.delay_max = self.config.get('niche_hunter.delay_max', 20)
        self.history_days = self.config.get('niche_hunter.history_days', 30)
    
    def setup_logging(self):
        """设置日志"""
        log_config = self.config.get('logging', {})
        log_level = log_config.get('level', 'INFO')
        log_file = log_config.get('file', './logs/niche_hunter.log')
        from pathlib import Path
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
        运行一次完整的选品流程
        
        Returns:
            Dict: 包含发现的选品机会
        """
        logger.info("=" * 50)
        logger.info("启动 Google Trends 选品机器人")
        logger.info("=" * 50)
        
        # 1. 获取启用的词根
        seed_words = []
        
        # 优先从飞书多维表格读取（如果配置了）
        if self.feishu_base:
            try:
                seed_words = self.feishu_base.get_enabled_seed_words()
            except Exception as e:
                logger.warning(f"从飞书读取词根失败: {e}，尝试从配置文件读取")
        
        # 如果飞书没有配置或读取失败，从配置文件读取
        if not seed_words:
            seed_words = self.config.get('niche_hunter.seed_words', [])
        
        if not seed_words:
            logger.warning("没有启用的词根，请先配置")
            return {
                'opportunities': [],
                'stats': {'seed_words': 0, 'new_keywords': 0, 'opportunities': 0},
                'timestamp': datetime.now().isoformat()
            }
        
        logger.info(f"找到 {len(seed_words)} 个启用的词根")
        
        # 2. 获取历史记录（用于去重）
        history_keywords = set()
        
        # 优先从飞书多维表格读取（如果配置了）
        if self.feishu_base:
            try:
                history_keywords = self.feishu_base.get_recent_keywords(days=self.history_days)
            except Exception as e:
                logger.warning(f"从飞书读取历史记录失败: {e}，使用本地记录")
        
        # 如果飞书没有配置或读取失败，从本地文件读取
        if not history_keywords:
            history_keywords = self._get_local_history_keywords()
        
        logger.info(f"历史记录中有 {len(history_keywords)} 个关键词（{self.history_days} 天内）")
        
        # 3. 抓取飙升关键词
        all_keywords = []
        for i, seed_word in enumerate(seed_words, 1):
            try:
                logger.info(f"[{i}/{len(seed_words)}] 正在抓取词根: {seed_word}")
                keywords = self._fetch_rising_keywords(seed_word)
                
                # 去重
                new_keywords = [
                    kw for kw in keywords
                    if kw['keyword'].lower() not in history_keywords
                ]
                
                all_keywords.extend(new_keywords)
                logger.info(f"  发现 {len(new_keywords)} 个新关键词（共 {len(keywords)} 个）")
                
                # 延迟（防封）
                if i < len(seed_words):
                    delay = random.randint(self.delay_min, self.delay_max)
                    logger.info(f"  等待 {delay} 秒...")
                    time.sleep(delay)
                    
            except Exception as e:
                error_str = str(e)
                logger.error(f"抓取词根 '{seed_word}' 失败: {e}")
                
                # 如果遇到 429 错误，等待更长时间
                if '429' in error_str or 'Too Many Requests' in error_str:
                    wait_minutes = 5
                    logger.warning(f"遇到 Google Trends 频率限制，等待 {wait_minutes} 分钟...")
                    logger.warning("建议：减少词根数量，或等待一段时间后重试")
                    time.sleep(wait_minutes * 60)
                    # 跳过剩余词根，避免继续触发限制
                    break
                continue
        
        if not all_keywords:
            logger.warning("未发现新关键词，可能原因：")
            logger.warning("  1. Google Trends 暂时没有飙升关键词")
            logger.warning("  2. 所有关键词都在历史记录中（已去重）")
            logger.warning("  3. 网络问题或 API 限制")
            
            # 即使没有新关键词，也保存空结果（用于 Web 界面）
            self._save_opportunities([])
            
            return {
                'opportunities': [],
                'stats': {
                    'seed_words': len(seed_words),
                    'new_keywords': 0,
                    'opportunities': 0
                },
                'timestamp': datetime.now().isoformat()
            }
        
        logger.info(f"共发现 {len(all_keywords)} 个新关键词")
        
        # 4. AI 分析
        logger.info("开始 AI 分析...")
        opportunities = []
        for i, kw_data in enumerate(all_keywords, 1):
            try:
                logger.info(f"[{i}/{len(all_keywords)}] 分析: {kw_data['keyword']}")
                analysis = self.ai_analyzer.analyze_keyword(
                    kw_data['keyword'],
                    seed_word=kw_data.get('seed_word', '')
                )
                
                # 降低过滤条件：只要分数 >= 2 就显示（即使 is_tool 为 False 也显示，让用户自己判断）
                score = analysis.get('score', 0)
                is_tool = analysis.get('is_tool', False)
                
                # 如果分数 >= 2，或者明确是工具类，就显示
                if score >= 2 or (is_tool and score >= 1):
                    opportunity = {
                        'keyword': kw_data['keyword'],
                        'seed_word': kw_data.get('seed_word', ''),
                        'growth_rate': kw_data.get('growth_rate', 0),
                        'tool_score': analysis.get('score', 0),
                        'intent': analysis.get('intent', ''),
                        'mvp_idea': analysis.get('mvp_idea', ''),
                        'discovered_at': datetime.now().isoformat(),
                        'status': '🆕 待看',
                    }
                    opportunities.append(opportunity)
                    logger.info(f"  ✓ 发现机会: {kw_data['keyword']} (分数: {analysis.get('score', 0)})")
                else:
                    logger.info(f"  ✗ 不适合: {kw_data['keyword']} (分数: {analysis.get('score', 0)})")
                
                # 延迟（避免 API 限制）
                if i < len(all_keywords):
                    time.sleep(1)
                    
            except Exception as e:
                logger.error(f"分析关键词 '{kw_data['keyword']}' 失败: {e}")
                continue
        
        logger.info(f"AI 分析完成，发现 {len(opportunities)} 个选品机会")
        
        # 5. 写入飞书多维表格（如果配置了）
        if opportunities and self.feishu_base:
            logger.info("写入飞书多维表格...")
            success_count = 0
            for opp in opportunities:
                try:
                    if self.feishu_base.add_opportunity(opp):
                        success_count += 1
                except Exception as e:
                    logger.error(f"写入机会 '{opp['keyword']}' 失败: {e}")
            
            logger.info(f"成功写入 {success_count}/{len(opportunities)} 个机会")
        elif opportunities:
            logger.info("飞书多维表格未配置，数据仅保存到本地")
        
        # 6. 发送通知（如果配置了）
        if opportunities:
            notification_config = self.config.get('notifications.feishu', {})
            if notification_config.get('enabled') and notification_config.get('webhook_url'):
                try:
                    message = self._format_notification(opportunities, len(seed_words))
                    self.feishu_notifier.send_simple_message(message)
                    logger.info("通知已发送")
                except Exception as e:
                    logger.error(f"发送通知失败: {e}")
        
        # 7. 保存到本地文件（用于 Web 界面展示）
        self._save_opportunities(opportunities)
        
        # 8. 返回结果
        result = {
            'opportunities': opportunities,
            'stats': {
                'seed_words': len(seed_words),
                'new_keywords': len(all_keywords),
                'opportunities': len(opportunities),
            },
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info("=" * 50)
        logger.info(f"选品流程完成，发现 {len(opportunities)} 个机会")
        logger.info("=" * 50)
        
        return result
    
    def _save_opportunities(self, opportunities: List[Dict]):
        """保存机会到本地文件（用于 Web 界面）"""
        try:
            from pathlib import Path
            import json
            
            data_dir = Path(self.config.get('storage.data_dir', './data'))
            data_dir.mkdir(exist_ok=True)
            data_file = data_dir / 'niche_opportunities.json'
            
            data = {
                'opportunities': opportunities,
                'last_updated': datetime.now().isoformat()
            }
            
            with open(data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"机会数据已保存到 {data_file}")
        except Exception as e:
            logger.error(f"保存机会数据失败: {e}")
    
    def _fetch_rising_keywords(self, seed_word: str) -> List[Dict]:
        """
        抓取指定词根的飙升关键词
        
        Args:
            seed_word: 词根
            
        Returns:
            List[Dict]: 关键词列表
        """
        try:
            # 清理词根（去除编号等前缀）
            clean_seed = seed_word.strip()
            # 去除开头的编号（如 "1. Translator" -> "Translator"）
            if clean_seed and clean_seed[0].isdigit():
                parts = clean_seed.split('.', 1)
                if len(parts) > 1:
                    clean_seed = parts[1].strip()
            
            if not clean_seed:
                logger.warning(f"词根 '{seed_word}' 清理后为空，跳过")
                return []
            
            logger.debug(f"使用清理后的词根: '{clean_seed}'")
            
            # 构建 payload
            self.pytrends.build_payload(
                [clean_seed],
                cat=0,
                timeframe='now 7-d',  # 过去7天
                geo='US'
            )
            
            # 等待一下（避免请求过快）
            import time
            time.sleep(1)
            
            # 获取相关查询
            related_queries = self.pytrends.related_queries()
            
            keywords = []
            
            if clean_seed in related_queries:
                # 获取飙升查询（Rising）
                rising = related_queries[clean_seed].get('rising')
                if rising is not None and not rising.empty:
                    logger.info(f"  找到 {len(rising)} 个飙升查询")
                    for _, row in rising.iterrows():
                        keywords.append({
                            'keyword': row['query'],
                            'seed_word': seed_word,  # 使用原始词根
                            'growth_rate': row.get('value', 0),  # 增长率
                            'type': 'rising',
                        })
                else:
                    logger.info(f"  未找到飙升查询")
            else:
                logger.warning(f"  词根 '{clean_seed}' 不在相关查询结果中")
            
            return keywords
            
        except Exception as e:
            logger.error(f"抓取词根 '{seed_word}' 失败: {e}")
            # 不抛出异常，返回空列表，继续处理下一个词根
            return []
    
    def _format_notification(self, opportunities: List[Dict], seed_words_count: int) -> str:
        """格式化通知消息"""
        message = f"🎯 今日选品日报\n\n"
        message += f"📊 统计:\n"
        message += f"  • 扫描词根: {seed_words_count} 个\n"
        message += f"  • 发现机会: {len(opportunities)} 个\n\n"
        
        message += f"🔥 Top {min(5, len(opportunities))} 机会:\n"
        for i, opp in enumerate(opportunities[:5], 1):
            message += f"{i}. {opp['keyword']} (分数: {opp['tool_score']}/5)\n"
        
        message += f"\n📋 点击查看详情: [飞书多维表格]"
        
        return message
    
    def _get_local_history_keywords(self) -> set:
        """从本地文件获取历史关键词"""
        try:
            from pathlib import Path
            import json
            
            data_dir = Path(self.config.get('storage.data_dir', './data'))
            data_file = data_dir / 'niche_opportunities.json'
            
            if not data_file.exists():
                return set()
            
            with open(data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            keywords = set()
            cutoff_date = datetime.now() - timedelta(days=self.history_days)
            
            for opp in data.get('opportunities', []):
                discovered_at = opp.get('discovered_at', '')
                if discovered_at:
                    try:
                        opp_date = datetime.fromisoformat(discovered_at.replace('Z', '+00:00'))
                        if opp_date >= cutoff_date:
                            keywords.add(opp.get('keyword', '').lower())
                    except:
                        pass
            
            return keywords
        except Exception as e:
            logger.error(f"读取本地历史记录失败: {e}")
            return set()

