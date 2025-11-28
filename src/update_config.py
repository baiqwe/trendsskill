#!/usr/bin/env python3
"""
更新配置的独立脚本
用于从命令行或 Web API 调用
"""
import sys
import json
import os
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config_manager import ConfigManager

if __name__ == '__main__':
    try:
        # 从标准输入读取 JSON 配置
        config_json = sys.stdin.read()
        if not config_json:
            print("ERROR: 未收到配置数据", file=sys.stderr)
            sys.exit(1)
        
        config = json.loads(config_json)
        
        # 更新配置
        manager = ConfigManager()
        success = manager.update_roblox_config(config)
        
        if success:
            print("OK")
            sys.exit(0)
        else:
            print("FAILED", file=sys.stderr)
            sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"ERROR: JSON 解析失败: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

