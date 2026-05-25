# -*- coding: utf-8 -*-
"""
一致性对账工具 — 检测并修复 Redis 与 MongoDB 之间的数据不一致

建议在凌晨低峰期定时运行（如 cron: 0 3 * * *）。

用法:
    python ConsistencyChecker.py
"""
import logging
import MongoUtil
import RedisUtil

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ConsistencyChecker:
    """Redis 与 MongoDB 一致性对账"""

    @staticmethod
    def run_daily_check():
        """
        每日对账：对比 Redis 缓存与 MongoDB 最新数据

        流程：
        1. 从 MongoDB elevators 集合获取所有电梯 ID
        2. 对每部电梯，比较 Redis 缓存时间戳与 MongoDB 最新时间戳
        3. 不一致时删除 Redis 缓存，下次读取自动回填

        Returns:
            dict: {
                'total': 总检查数,
                'consistent': 一致数,
                'repaired': 修复数,
                'errors': 错误数,
                'details': 不一致详情列表
            }
        """
        logger.info("开始一致性对账...")
        MongoUtil.MongodbModule.Init()
        RedisUtil.RedisUtil.Init()

        stats = {
            'total': 0,
            'consistent': 0,
            'repaired': 0,
            'errors': 0,
            'details': []
        }

        try:
            # 获取所有电梯 ID
            db = MongoUtil.MongodbModule.monClient[MongoUtil.MongodbModule.DB_NAME]
            elevators = db.elevators.find({}, {"_id": 1})

            for elevator in elevators:
                lift_id = elevator['_id']
                stats['total'] += 1

                try:
                    is_consistent = ConsistencyChecker._check_single(lift_id)
                    if is_consistent:
                        stats['consistent'] += 1
                    else:
                        stats['repaired'] += 1
                        stats['details'].append({
                            'lift_id': lift_id,
                            'action': 'cache_deleted'
                        })
                except Exception as e:
                    stats['errors'] += 1
                    stats['details'].append({
                        'lift_id': lift_id,
                        'error': str(e)
                    })
                    logger.error(f"对账异常 [{lift_id}]: {e}")

        except Exception as e:
            logger.error(f"对账流程异常: {e}")

        logger.info(
            f"对账完成: 总计={stats['total']}, "
            f"一致={stats['consistent']}, "
            f"修复={stats['repaired']}, "
            f"错误={stats['errors']}"
        )

        return stats

    @staticmethod
    def _check_single(lift_id):
        """
        检查单部电梯的一致性

        比较策略：
        - MongoDB 最新记录的时间戳 vs Redis 缓存的 post_time
        - 不一致时删除 Redis 缓存

        Args:
            lift_id: 电梯 ID

        Returns:
            bool: True=一致, False=已修复（删除缓存）
        """
        cache_key = f"elevator:{lift_id}:status"

        # 获取 MongoDB 最新状态
        mongo_status = MongoUtil.MongodbModule.find_latest_status(lift_id)
        if mongo_status is None:
            # MongoDB 无数据，跳过
            return True

        # 获取 Redis 缓存
        redis_status = RedisUtil.RedisUtil.getStatus(cache_key)
        if not redis_status:
            # Redis 无缓存，无需对账
            return True

        # 比较时间戳
        mongo_ts = str(mongo_status.get('ts', ''))
        redis_ts = redis_status.get('post_time', '')

        if mongo_ts == redis_ts:
            return True

        # 不一致：删除缓存，下次读取自动回填
        logger.warning(
            f"缓存不一致 [{lift_id}]: MongoDB ts={mongo_ts}, Redis post_time={redis_ts}"
        )
        RedisUtil.RedisUtil.delete_key(cache_key)
        return False

    @staticmethod
    def check_single_lift(lift_id):
        """
        检查单部电梯的一致性（供外部调用）

        Args:
            lift_id: 电梯 ID

        Returns:
            dict: {'consistent': bool, 'mongo_ts': str, 'redis_ts': str}
        """
        MongoUtil.MongodbModule.Init()
        RedisUtil.RedisUtil.Init()

        cache_key = f"elevator:{lift_id}:status"
        mongo_status = MongoUtil.MongodbModule.find_latest_status(lift_id)
        redis_status = RedisUtil.RedisUtil.getStatus(cache_key)

        mongo_ts = str(mongo_status.get('ts', '')) if mongo_status else ''
        redis_ts = redis_status.get('post_time', '') if redis_status else ''

        return {
            'consistent': mongo_ts == redis_ts,
            'mongo_ts': mongo_ts,
            'redis_ts': redis_ts
        }


def main():
    stats = ConsistencyChecker.run_daily_check()
    if stats['details']:
        logger.info("不一致详情:")
        for detail in stats['details']:
            logger.info(f"  {detail}")


if __name__ == '__main__':
    main()
