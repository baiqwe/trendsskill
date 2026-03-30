#!/usr/bin/env python3
"""验证 Google Trends 扫描器关键词列表"""
import yaml
from pathlib import Path

USER_KEYWORDS = [
    "Translator", "Generator", "Example", "Convert", "Online", "Downloader",
    "Maker", "Creator", "Editor", "Processor", "Designer", "Compiler",
    "Analyzer", "Evaluator", "Sender", "Receiver", "Interpreter", "Uploader",
    "Calculator", "Sample", "Template", "Format", "Builder", "Scheme",
    "Pattern", "Checker", "Detector", "Scraper", "Manager", "Explorer",
    "Dashboard", "Planner", "Tracker", "Recorder", "Optimizer", "Scheduler",
    "Converter", "Viewer", "Extractor", "Monitor", "Notifier", "Verifier",
    "Simulator", "Assistant", "Constructor", "Comparator", "Navigator",
    "Syncer", "Connector", "Cataloger", "Responder"
]

def validate_keywords():
    config_path = Path("config.yaml")

    if not config_path.exists():
        print(f"❌ 配置文件不存在: {config_path}")
        return False

    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    config_keywords = config.get('niche_hunter', {}).get('seed_words', [])

    print("=" * 60)
    print("Google Trends 关键词列表验证")
    print("=" * 60)

    user_count = len(USER_KEYWORDS)
    config_count = len(config_keywords)

    print(f"\n📊 统计信息:")
    print(f"  用户提供的列表: {user_count} 个关键词")
    print(f"  配置文件中的列表: {config_count} 个关键词")

    user_set = set(USER_KEYWORDS)
    config_set = set(config_keywords)

    if user_set == config_set:
        print(f"\n✅ 关键词列表完全一致！")
        print(f"   共 {user_count} 个关键词")
        return True
    else:
        print(f"\n❌ 关键词列表不一致！")

        only_in_user = user_set - config_set
        only_in_config = config_set - user_set

        if only_in_user:
            print(f"\n⚠️  只在用户列表中 ({len(only_in_user)} 个):")
            for kw in sorted(only_in_user):
                print(f"   - {kw}")

        if only_in_config:
            print(f"\n⚠️  只在配置文件中 ({len(only_in_config)} 个):")
            for kw in sorted(only_in_config):
                print(f"   - {kw}")

        return False

def print_keywords():
    print("\n" + "=" * 60)
    print("关键词列表 (按字母顺序)")
    print("=" * 60)

    for i, kw in enumerate(sorted(USER_KEYWORDS), 1):
        print(f"{i:2d}. {kw}")

    print(f"\n总计: {len(USER_KEYWORDS)} 个关键词")

def categorize_keywords():
    print("\n" + "=" * 60)
    print("关键词分类")
    print("=" * 60)

    categories = {
        "工具与实用程序": [
            "Translator", "Generator", "Converter", "Downloader", "Uploader",
            "Calculator", "Builder", "Compiler", "Extractor", "Viewer"
        ],
        "内容与结构": [
            "Example", "Sample", "Template", "Format", "Pattern", "Scheme"
        ],
        "创建与编辑": [
            "Maker", "Creator", "Editor", "Designer", "Constructor"
        ],
        "分析与处理": [
            "Processor", "Analyzer", "Evaluator", "Checker", "Detector",
            "Scraper", "Comparator", "Verifier"
        ],
        "通信与传输": [
            "Sender", "Receiver", "Interpreter", "Syncer", "Connector"
        ],
        "管理与监控": [
            "Manager", "Monitor", "Notifier", "Tracker", "Recorder",
            "Planner", "Scheduler", "Optimizer"
        ],
        "探索与导航": [
            "Explorer", "Navigator", "Dashboard", "Assistant"
        ],
        "系统与模拟": [
            "Simulator", "Cataloger", "Responder"
        ]
    }

    for category, keywords in categories.items():
        print(f"\n{category}:")
        for kw in keywords:
            print(f"  - {kw}")

def main():
    is_valid = validate_keywords()
    print_keywords()
    categorize_keywords()

    print("\n" + "=" * 60)
    if is_valid:
        print("✅ 验证通过：配置文件中的关键词列表与用户提供的列表完全一致")
    else:
        print("❌ 验证失败：配置文件中的关键词列表与用户提供的列表不一致")
    print("=" * 60)

    return is_valid

if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
