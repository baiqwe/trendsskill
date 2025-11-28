#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Roblox 游戏监控 CLI 工具
"""
import sys
import argparse
from pathlib import Path
from loguru import logger

from src.roblox_monitor import RobloxGameMonitor


def main():
    parser = argparse.ArgumentParser(description='Roblox 游戏监控工具')
    parser.add_argument(
        '--config',
        type=str,
        default='config.yaml',
        help='配置文件路径（默认: config.yaml）'
    )
    parser.add_argument(
        '--once',
        action='store_true',
        help='只运行一次，不启用定时任务'
    )
    
    args = parser.parse_args()
    
    config_path = Path(args.config)
    if not config_path.exists():
        logger.error(f"配置文件 {args.config} 不存在")
        sys.exit(1)
    
    try:
        monitor = RobloxGameMonitor(config_path=str(config_path))
        
        if args.once:
            logger.info("运行一次监控任务...")
            result = monitor.run()
            
            # 打印结果
            print("\n" + "=" * 50)
            print("Roblox 游戏监控结果")
            print("=" * 50)
            print(f"时间: {result['timestamp']}")
            print(f"平台统计: {result['stats']}")
            print(f"发现游戏数量: {result['total_games']} 个")
            print("\nTop 10 游戏:")
            for i, game in enumerate(result['games'][:10], 1):
                print(f"  {i}. {game['name']} (趋势分数: {game.get('trend_score', 0):.2f})")
                print(f"     来源: {', '.join(game.get('sources', []))}")
                if game.get('players'):
                    print(f"     在线人数: {game['players']}")
                if game.get('change_24h'):
                    print(f"     24h变化: {game['change_24h']*100:.1f}%")
            print("=" * 50)
        else:
            # 定时任务模式
            import schedule
            import time
            
            scheduler_config = monitor.config.get('scheduler', {})
            interval_hours = scheduler_config.get('interval_hours', 6)
            
            logger.info(f"启动定时任务，每 {interval_hours} 小时运行一次")
            
            schedule.every(interval_hours).hours.do(monitor.run)
            
            # 立即运行一次
            monitor.run()
            
            # 保持运行
            while True:
                schedule.run_pending()
                time.sleep(60)
    
    except KeyboardInterrupt:
        logger.info("程序被用户中断")
        sys.exit(0)
    except Exception as e:
        logger.exception(f"程序运行出错: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

