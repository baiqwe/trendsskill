"""
配置管理模块
"""
import os
import yaml
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, Any

# 加载环境变量
load_dotenv()


class Config:
    """配置管理类"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        if not self.config_path.exists():
            raise FileNotFoundError(
                f"配置文件 {config_path} 不存在。请复制 config.example.yaml 为 config.yaml 并配置。"
            )
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        # 从环境变量覆盖配置
        self._load_env_overrides()
    
    def _load_env_overrides(self):
        """从环境变量覆盖配置"""
        # Reddit
        if os.getenv('REDDIT_CLIENT_ID'):
            self.config['platforms']['reddit']['api']['client_id'] = os.getenv('REDDIT_CLIENT_ID')
        if os.getenv('REDDIT_CLIENT_SECRET'):
            self.config['platforms']['reddit']['api']['client_secret'] = os.getenv('REDDIT_CLIENT_SECRET')
        
        # YouTube
        if os.getenv('YOUTUBE_API_KEY'):
            self.config['platforms']['youtube']['api_key'] = os.getenv('YOUTUBE_API_KEY')
        
        # Twitter
        if os.getenv('TWITTER_BEARER_TOKEN'):
            self.config['platforms']['twitter']['api']['bearer_token'] = os.getenv('TWITTER_BEARER_TOKEN')
        
        # Telegram
        if os.getenv('TELEGRAM_BOT_TOKEN'):
            self.config['notifications']['telegram']['bot_token'] = os.getenv('TELEGRAM_BOT_TOKEN')
        if os.getenv('TELEGRAM_CHAT_ID'):
            self.config['notifications']['telegram']['chat_id'] = os.getenv('TELEGRAM_CHAT_ID')
        
        # Discord
        if os.getenv('DISCORD_WEBHOOK_URL'):
            self.config['notifications']['discord']['webhook_url'] = os.getenv('DISCORD_WEBHOOK_URL')
        
        # 飞书
        if os.getenv('FEISHU_WEBHOOK_URL'):
            self.config['notifications']['feishu']['webhook_url'] = os.getenv('FEISHU_WEBHOOK_URL')
        
        # 钉钉
        if os.getenv('DINGTALK_WEBHOOK_URL'):
            self.config['notifications']['dingtalk']['webhook_url'] = os.getenv('DINGTALK_WEBHOOK_URL')
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """获取配置值，支持点号分隔的路径"""
        keys = key_path.split('.')
        value = self.config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value
    
    def get_platform_config(self, platform: str) -> Dict:
        """获取平台配置"""
        return self.config.get('platforms', {}).get(platform, {})
    
    def is_platform_enabled(self, platform: str) -> bool:
        """检查平台是否启用"""
        return self.get_platform_config(platform).get('enabled', False)




