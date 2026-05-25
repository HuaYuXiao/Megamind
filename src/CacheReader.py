# -*- coding: utf-8 -*-
"""
缓存读取服务 — Redis 优先，MongoDB 降级兜底

提供电梯状态和传感器数据的统一读取接口。
读取策略：优先查 Redis → Miss 时降级到 MongoDB → 回填 Redis。
"""
import logging
import MongoUtil
import RedisUtil

logger = logging.getLogger(__name__)

# 缓存 TTL（秒）
CACHE_TTL = 300


class CacheReader:
    """缓存读取服务"""

    @staticmethod
    def get_elevator_status(lift_id):
        """
        获取电梯运行状态

        读取策略：
        1. 优先从 Redis Hash 读取
        2. Redis Miss 时降级到 MongoDB 查询
        3. 查询成功后回填 Redis

        Args:
            lift_id: 电梯 ID（如 'QEBL8'）

        Returns:
            dict: 电梯状态数据，包含 result_id, lift_id, floor_id 等字段
        """
        cache_key = f"elevator:{lift_id}:status"

        # 1. 尝试 Redis
        cached = RedisUtil.RedisUtil.getStatus(cache_key)
        if cached and cached.get('lift_id'):
            logger.debug(f"Redis 命中: {cache_key}")
            return cached

        # 2. Redis Miss → 降级到 MongoDB
        logger.debug(f"Redis Miss，降级查询 MongoDB: {lift_id}")
        mongo_status = MongoUtil.MongodbModule.find_latest_status(lift_id)

        if mongo_status is None:
            logger.warning(f"电梯状态不存在: {lift_id}")
            return None

        # 3. 构造状态数据并回填 Redis
        status = {
            'result_id': str(mongo_status.get('result_id', '')),
            'lift_id': lift_id,
            'floor_id': str(mongo_status.get('floor_id', '')),
            'last_status': str(mongo_status.get('last_status', '')),
            'period_start': str(mongo_status.get('period_start', '')),
            'period_end': str(mongo_status.get('period_end', '')),
            'post_time': str(mongo_status.get('post_time', '')),
            'is_reset': str(mongo_status.get('is_reset', '0'))
        }

        RedisUtil.RedisUtil.set_status_with_ttl(cache_key, status, CACHE_TTL)
        logger.debug(f"Redis 回填: {cache_key}")

        return status

    @staticmethod
    def get_sensor_data(point_ids, start_time, end_time):
        """
        获取传感器时序数据

        传感器数据量大（180亿条），不适合缓存到 Redis，
        直接查询 MongoDB。

        Args:
            point_ids: list, 测点 ID 列表
            start_time: datetime, 起始时间
            end_time: datetime, 结束时间

        Returns:
            dict: {timestamp_str: {point_id: value}}
        """
        return MongoUtil.MongodbModule.findTimeSeries(point_ids, start_time, end_time)

    @staticmethod
    def invalidate_cache(lift_id):
        """
        主动失效缓存

        Args:
            lift_id: 电梯 ID

        Returns:
            int: 删除的键数量
        """
        cache_key = f"elevator:{lift_id}:status"
        return RedisUtil.RedisUtil.delete_key(cache_key)
