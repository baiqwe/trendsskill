"""
钉钉通知模块
"""
from typing import List, Tuple
from loguru import logger
import requests
import json
from ..config import Config


class DingtalkNotifier:
    """钉钉通知器（使用Webhook）"""
    
    def __init__(self, config: Config):
        self.config = config
        self.notification_config = config.get('notifications.dingtalk', {})
        self.enabled = self.notification_config.get('enabled', False)
        self.webhook_url = self.notification_config.get('webhook_url')
    
    def send_keywords(self, keywords: List[Tuple[str, float]], platform: str = None):
        """
        发送关键词到钉钉
        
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
            
            # 钉钉Webhook格式
            payload = {
                "msgtype": "text",
                "text": {
                    "content": f"{title}\n\n{content}"
                }
            }
            
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            if result.get('errcode') != 0:
                raise Exception(f"钉钉API返回错误: {result.get('errmsg')}")
            
            logger.info(f"成功发送钉钉通知（{len(keywords)}个关键词）")
        except Exception as e:
            logger.error(f"钉钉通知失败: {e}")




