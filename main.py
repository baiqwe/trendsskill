#!/usr/bin/env python3
"""
新词监控工具 - 主入口
"""
import sys
import argparse
from pathlib import Path
from loguru import logger

from src.trend_monitor import TrendMonitor


def main():
    parser = argparse.ArgumentParser(description='新词监控工具 - 捕捉社交媒体上的Zero-Day热词')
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
    
    # 检查配置文件
    config_path = Path(args.config)
    if not config_path.exists():
        logger.error(f"配置文件 {args.config} 不存在")
        logger.info("请复制 config.example.yaml 为 config.yaml 并配置")
        sys.exit(1)
    
    try:
        monitor = TrendMonitor(config_path=str(config_path))
        
        if args.once:
            # 只运行一次
            logger.info("运行一次监控任务...")
            result = monitor.run()
            
            # 打印结果
            print("\n" + "=" * 50)
            print("监控结果")
            print("=" * 50)
            print(f"时间: {result['timestamp']}")
            print(f"平台统计: {result['stats']}")
            print(f"总数据量: {result['total_posts']} 条")
            print(f"关键词数量: {len(result['keywords'])} 个")
            print("\nTop 10 关键词:")
            for i, (keyword, score) in enumerate(result['keywords'][:10], 1):
                print(f"  {i}. {keyword} (分数: {score:.2f})")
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
                time.sleep(60)  # 每分钟检查一次
    
    except KeyboardInterrupt:
        logger.info("程序被用户中断")
        sys.exit(0)
    except Exception as e:
        logger.exception(f"程序运行出错: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()




