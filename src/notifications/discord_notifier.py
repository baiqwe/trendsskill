"""
Discord通知模块
"""
from typing import List, Tuple
from loguru import logger
import requests
from ..config import Config


class DiscordNotifier:
    """Discord通知器（使用Webhook）"""
    
    def __init__(self, config: Config):
        self.config = config
        self.notification_config = config.get('notifications.discord', {})
        self.enabled = self.notification_config.get('enabled', False)
        self.webhook_url = self.notification_config.get('webhook_url')
    
    def send_keywords(self, keywords: List[Tuple[str, float]], platform: str = None):
        """
        发送关键词到Discord
        
        Args:
            keywords: (关键词, 分数) 列表
            platform: 平台名称（可选）
        """
        if not self.enabled or not self.webhook_url:
            return
        
        try:
            # Discord Webhook格式
            title = "🔥 今日热词监控"
            if platform:
                title += f" - {platform}"
            
            description = f"共发现 **{len(keywords)}** 个热门关键词：\n\n"
            
            # 构建关键词列表（限制前20个）
            keyword_list = []
            for i, (keyword, score) in enumerate(keywords[:20], 1):
                keyword_list.append(f"{i}. `{keyword}` (分数: {score:.2f})")
            
            if len(keywords) > 20:
                keyword_list.append(f"\n... 还有 {len(keywords) - 20} 个关键词")
            
            description += "\n".join(keyword_list)
            
            payload = {
                "embeds": [{
                    "title": title,
                    "description": description,
                    "color": 0xff6b6b,  # 红色
                    "timestamp": None  # Discord会自动添加
                }]
            }
            
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()
            
            logger.info(f"成功发送Discord通知（{len(keywords)}个关键词）")
        except Exception as e:
            logger.error(f"Discord通知失败: {e}")
    
    def send_simple_message(self, message: str):
        """发送简单文本消息"""
        if not self.enabled or not self.webhook_url:
            return
        
        try:
            payload = {"content": message}
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()
        except Exception as e:
            logger.error(f"Discord消息发送失败: {e}")




