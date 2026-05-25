# -*- coding: utf-8 -*-
"""
Redis 数据访问层 — 电梯运行状态缓存
"""
import logging
import redis
import ConstantUtil

logger = logging.getLogger(__name__)

# 电梯状态 Hash 的字段列表
STATUS_FIELDS = [
    'result_id', 'lift_id', 'floor_id', 'last_status',
    'period_start', 'period_end', 'post_time', 'is_reset'
]

# 默认缓存过期时间（秒）
DEFAULT_TTL = 300


class RedisUtil(object):

    pool = None

    @staticmethod
    def Init():
        """初始化 Redis 连接池"""
        if RedisUtil.pool is not None:
            return
        RedisUtil.pool = redis.ConnectionPool(
            host=ConstantUtil.ConstantModule.redisIP,
            port=ConstantUtil.ConstantModule.redisPort,
            password=ConstantUtil.ConstantModule.redisPassword,
            decode_responses=True,
            db=ConstantUtil.ConstantModule.redisDB
        )

    @staticmethod
    def _get_client():
        """获取 Redis 客户端实例"""
        return redis.Redis(connection_pool=RedisUtil.pool)

    @staticmethod
    def setString(key, value):
        """设置字符串键值"""
        try:
            r = RedisUtil._get_client()
            r.set(key, value)
        except Exception as e:
            logger.error(f"Redis setString 失败: key={key}, error={e}")

    @staticmethod
    def getString(key):
        """获取字符串值"""
        try:
            r = RedisUtil._get_client()
            return r.get(key)
        except Exception as e:
            logger.error(f"Redis getString 失败: key={key}, error={e}")
            return None

    @staticmethod
    def setStatus(key, value):
        """设置电梯状态 Hash（无 TTL）"""
        try:
            r = RedisUtil._get_client()
            mapping = {field: value.get(field, '') for field in STATUS_FIELDS}
            r.hset(key, mapping=mapping)
        except Exception as e:
            logger.error(f"Redis setStatus 失败: key={key}, error={e}")

    @staticmethod
    def set_status_with_ttl(key, value, ttl=DEFAULT_TTL):
        """设置电梯状态 Hash 并附带 TTL 过期时间"""
        try:
            r = RedisUtil._get_client()
            mapping = {field: value.get(field, '') for field in STATUS_FIELDS}
            pipe = r.pipeline()
            pipe.hset(key, mapping=mapping)
            pipe.expire(key, ttl)
            pipe.execute()
        except Exception as e:
            logger.error(f"Redis set_status_with_ttl 失败: key={key}, error={e}")

    @staticmethod
    def getStatus(key):
        """获取电梯状态 Hash 全部字段"""
        try:
            r = RedisUtil._get_client()
            return r.hgetall(key)
        except Exception as e:
            logger.error(f"Redis getStatus 失败: key={key}, error={e}")
            return {}

    @staticmethod
    def delete_key(key):
        """删除缓存键"""
        try:
            r = RedisUtil._get_client()
            return r.delete(key)
        except Exception as e:
            logger.error(f"Redis delete_key 失败: key={key}, error={e}")
            return 0

    @staticmethod
    def exists(key):
        """检查键是否存在"""
        try:
            r = RedisUtil._get_client()
            return r.exists(key)
        except Exception as e:
            logger.error(f"Redis exists 失败: key={key}, error={e}")
            return 0
