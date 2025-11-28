"""
飞书通知模块
"""
from typing import List, Tuple, Optional
from loguru import logger
import requests
import json
from ..config import Config


class FeishuNotifier:
    """飞书通知器（使用Webhook）"""
    
    def __init__(self, config: Config):
        self.config = config
        self.notification_config = config.get('notifications.feishu', {})
        self.enabled = self.notification_config.get('enabled', False)
        self.webhook_url = self.notification_config.get('webhook_url')
    
    def send_keywords(self, keywords: List[Tuple[str, float]], platform: str = None):
        """
        发送关键词到飞书
        
        Args:
            keywords: (关键词, 分数) 列表
            platform: 平台名称（可选）
        """
        if not self.enabled or not self.webhook_url:
            return
        
        try:
            title = "🔥 今日热词监控"
            if platform:
                title += f" - {platform}"
            
            # 构建关键词列表
            keyword_text = []
            for i, (keyword, score) in enumerate(keywords[:20], 1):
                keyword_text.append(f"{i}. {keyword} (分数: {score:.2f})")
            
            if len(keywords) > 20:
                keyword_text.append(f"\n... 还有 {len(keywords) - 20} 个关键词")
            
            content = f"共发现 {len(keywords)} 个热门关键词：\n\n" + "\n".join(keyword_text)
            
            # 飞书Webhook格式
            payload = {
                "msg_type": "text",
                "content": {
                    "text": f"{title}\n\n{content}"
                }
            }
            
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()
            
            logger.info(f"成功发送飞书通知（{len(keywords)}个关键词）")
        except Exception as e:
            logger.error(f"飞书通知失败: {e}")
    
    def send_simple_message(self, message: str):
        """
        发送简单文本消息
        
        Args:
            message: 消息内容
        """
        if not self.enabled or not self.webhook_url:
            return
        
        try:
            payload = {
                "msg_type": "text",
                "content": {
                    "text": message
                }
            }
            
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()
            
            logger.info("成功发送飞书通知")
        except Exception as e:
            logger.error(f"飞书通知失败: {e}")
    
    def send_card_message(self, title: str, content: str, button_text: Optional[str] = None, button_url: Optional[str] = None):
        """
        发送卡片消息（更美观）
        
        Args:
            title: 标题
            content: 内容
            button_text: 按钮文字
            button_url: 按钮链接
        """
        if not self.enabled or not self.webhook_url:
            return
        
        try:
            elements = [
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": content
                    }
                }
            ]
            
            if button_text and button_url:
                elements.append({
                    "tag": "action",
                    "actions": [
                        {
                            "tag": "button",
                            "text": {
                                "tag": "plain_text",
                                "content": button_text
                            },
                            "type": "default",
                            "url": button_url
                        }
                    ]
                })
            
            payload = {
                "msg_type": "interactive",
                "card": {
                    "config": {
                        "wide_screen_mode": True
                    },
                    "header": {
                        "title": {
                            "tag": "plain_text",
                            "content": title
                        },
                        "template": "blue"
                    },
                    "elements": elements
                }
            }
            
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()
            
            logger.info("成功发送飞书卡片通知")
        except Exception as e:
            logger.error(f"飞书卡片通知失败: {e}")



