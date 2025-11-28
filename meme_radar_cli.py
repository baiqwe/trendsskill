#!/usr/bin/env python3
"""
梗雷达系统 CLI 工具
"""
import sys
import argparse
from pathlib import Path
from loguru import logger

from src.meme_radar import MemeRadar


def main():
    parser = argparse.ArgumentParser(description='梗雷达系统 - 自动捕捉新梗')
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
    parser.add_argument(
        '--chart',
        action='store_true',
        help='显示每日新梗榜单'
    )
    
    args = parser.parse_args()
    
    config_path = Path(args.config)
    if not config_path.exists():
        logger.error(f"配置文件 {args.config} 不存在")
        sys.exit(1)
    
    try:
        radar = MemeRadar(config_path=str(config_path))
        
        if args.chart:
            # 显示每日榜单
            memes = radar.get_daily_meme_chart()
            print("\n" + "=" * 50)
            print("每日新梗榜单")
            print("=" * 50)
            if not memes:
                print("暂无今日新梗")
            else:
                for i, meme in enumerate(memes[:20], 1):
                    print(f"\n{i}. {meme['term']}")
                    print(f"   类别: {meme.get('category', 'unknown')}")
                    print(f"   病毒传播分数: {meme.get('virality_score', 0):.2f}")
                    print(f"   出现次数: {meme.get('occurrences', 0)}")
                    print(f"   平台: {', '.join(meme.get('platforms', []))}")
                    if meme.get('description'):
                        print(f"   描述: {meme['description'][:100]}")
            print("=" * 50)
        elif args.once:
            # 只运行一次
            logger.info("运行一次梗雷达扫描...")
            result = radar.run()
            
            # 打印结果
            print("\n" + "=" * 50)
            print("梗雷达扫描结果")
            print("=" * 50)
            print(f"时间: {result['timestamp']}")
            print(f"平台统计: {result['stats']}")
            print(f"总数据量: {result['total_posts']} 条")
            print(f"检测到新梗数量: {len(result['memes'])} 个")
            print("\nTop 10 新梗:")
            for i, meme in enumerate(result['memes'][:10], 1):
                print(f"  {i}. {meme['term']} (分数: {meme.get('virality_score', 0):.2f})")
                print(f"     类别: {meme.get('category', 'unknown')}")
                print(f"     平台: {', '.join(meme.get('platforms', []))}")
            print("=" * 50)
        else:
            # 定时任务模式
            import schedule
            import time
            
            scheduler_config = radar.config.get('scheduler', {})
            interval_hours = scheduler_config.get('interval_hours', 6)
            
            logger.info(f"启动定时任务，每 {interval_hours} 小时运行一次")
            
            schedule.every(interval_hours).hours.do(radar.run)
            
            # 立即运行一次
            radar.run()
            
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



