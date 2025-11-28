#!/usr/bin/env python3
"""
Google Trends 选品机器人 CLI 工具
"""
import sys
import argparse
from pathlib import Path
from loguru import logger

from src.niche_hunter import NicheHunter


def main():
    parser = argparse.ArgumentParser(description='Google Trends 选品机器人')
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
        hunter = NicheHunter(config_path=str(config_path))
        
        if args.once:
            logger.info("运行一次选品流程...")
            result = hunter.run()
            
            # 打印结果
            print("\n" + "=" * 50)
            print("选品结果")
            print("=" * 50)
            print(f"时间: {result['timestamp']}")
            print(f"统计: {result['stats']}")
            print(f"发现机会数量: {len(result['opportunities'])} 个")
            print("\nTop 10 机会:")
            for i, opp in enumerate(result['opportunities'][:10], 1):
                print(f"  {i}. {opp['keyword']} (分数: {opp.get('tool_score', 0)}/5)")
                print(f"     来源: {opp.get('seed_word', '')}")
                print(f"     意图: {opp.get('intent', '')[:50]}")
            print("=" * 50)
        else:
            # 定时任务模式
            import schedule
            import time
            
            scheduler_config = hunter.config.get('niche_hunter.scheduler', {})
            run_time = scheduler_config.get('run_time', '08:00')  # 默认早上8点
            
            logger.info(f"启动定时任务，每天 {run_time} 运行")
            
            schedule.every().day.at(run_time).do(hunter.run)
            
            # 立即运行一次
            hunter.run()
            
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


