"""
配置管理工具
用于从 Web 界面更新配置
"""
import yaml
import json
from pathlib import Path
from typing import Dict, Any


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
    
    def get_roblox_config(self) -> Dict[str, Any]:
        """获取 Roblox 监控配置"""
        if not self.config_path.exists():
            return self._get_default_config()
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        return {
            'rolimons': config.get('platforms', {}).get('rolimons', {
                'enabled': False,
                'keywords': ['brainrot', 'rng', 'tycoon'],
                'min_growth_rate': 2.0,
                'min_players': 50,
            }),
            'tiktok_roblox': config.get('platforms', {}).get('tiktok_roblox', {
                'enabled': False,
                'search_keywords': ['roblox codes'],
                'game_keywords': ['brainrot', 'rng'],
            }),
            'google_trends': config.get('platforms', {}).get('google_trends', {
                'enabled': False,
                'base_keywords': ['roblox codes'],
            }),
        }
    
    def update_roblox_config(self, roblox_config: Dict[str, Any]) -> bool:
        """更新 Roblox 监控配置"""
        try:
            # 读取现有配置
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config = yaml.safe_load(f)
            else:
                config = {}
            
            # 确保 platforms 存在
            if 'platforms' not in config:
                config['platforms'] = {}
            
            # 更新配置
            config['platforms']['rolimons'] = roblox_config['rolimons']
            config['platforms']['tiktok_roblox'] = roblox_config['tiktok_roblox']
            config['platforms']['google_trends'] = roblox_config['google_trends']
            
            # 保存配置
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
            
            return True
        except Exception as e:
            print(f"更新配置失败: {e}")
            return False
    
    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置（优化版，更容易匹配）"""
        return {
            'rolimons': {
                'enabled': False,
                'keywords': [],  # 空数组 = 匹配所有游戏（更容易）
                'min_growth_rate': 1.5,  # 150% 增长率
                'min_players': 20,  # 20 人在线
            },
            'tiktok_roblox': {
                'enabled': False,
                'search_keywords': ['roblox codes', 'roblox new game'],
                'game_keywords': ['brainrot', 'rng', 'tycoon'],
            },
            'google_trends': {
                'enabled': False,
                'base_keywords': ['roblox codes', 'roblox new game'],
            },
        }


if __name__ == '__main__':
    # 测试
    manager = ConfigManager()
    config = manager.get_roblox_config()
    print(json.dumps(config, indent=2, ensure_ascii=False))

