"""
Telegram通知模块
"""
from typing import List, Tuple
from loguru import logger
from ..config import Config

try:
    from telegram import Bot
    from telegram.error import TelegramError
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False
    logger.warning("python-telegram-bot未安装，Telegram通知不可用")


class TelegramNotifier:
    """Telegram通知器"""
    
    def __init__(self, config: Config):
        self.config = config
        self.notification_config = config.get('notifications.telegram', {})
        self.enabled = self.notification_config.get('enabled', False)
        self.bot_token = self.notification_config.get('bot_token')
        self.chat_id = self.notification_config.get('chat_id')
        
        self.bot = None
        if self.enabled and self.bot_token and TELEGRAM_AVAILABLE:
            try:
                self.bot = Bot(token=self.bot_token)
            except Exception as e:
                logger.error(f"Telegram Bot初始化失败: {e}")
    
    def send_keywords(self, keywords: List[Tuple[str, float]], platform: str = None):
        """
        发送关键词到Telegram
        
        Args:
            keywords: (关键词, 分数) 列表
            platform: 平台名称（可选）
        """
        if not self.enabled or not self.bot or not self.chat_id:
            return
        
        try:
            # 格式化消息
            message = self._format_message(keywords, platform)
            
            # 发送消息（Telegram消息最大长度4096字符）
            if len(message) > 4096:
                # 分段发送
                chunks = [message[i:i+4000] for i in range(0, len(message), 4000)]
                for chunk in chunks:
                    self.bot.send_message(chat_id=self.chat_id, text=chunk, parse_mode='Markdown')
            else:
                self.bot.send_message(chat_id=self.chat_id, text=message, parse_mode='Markdown')
            
            logger.info(f"成功发送Telegram通知（{len(keywords)}个关键词）")
        except TelegramError as e:
            logger.error(f"Telegram发送失败: {e}")
        except Exception as e:
            logger.error(f"Telegram通知异常: {e}")
    
    def _format_message(self, keywords: List[Tuple[str, float]], platform: str = None) -> str:
        """格式化消息"""
        title = "🔥 今日热词监控"
        if platform:
            title += f" - {platform}"
        
        message = f"*{title}*\n\n"
        message += f"共发现 {len(keywords)} 个热门关键词：\n\n"
        
        for i, (keyword, score) in enumerate(keywords[:20], 1):  # 限制前20个
            message += f"{i}. `{keyword}` (分数: {score:.2f})\n"
        
        if len(keywords) > 20:
            message += f"\n... 还有 {len(keywords) - 20} 个关键词"
        
        return message




