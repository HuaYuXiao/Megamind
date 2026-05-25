# -*- coding: utf-8 -*-
"""
缓存同步 Worker — 消费 Kafka 变更事件，异步更新 Redis 缓存

用法:
    python CacheSyncWorker.py

启动后持续监听 elevator_status_change topic，
将电梯状态变更同步到 Redis Hash。
"""
import signal
import sys
import logging
import ConstantUtil
import RedisUtil
from KafkaUtil import KafkaModule

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 缓存 TTL（秒）
CACHE_TTL = 300


class CacheSyncWorker:
    """缓存同步 Worker"""

    def __init__(self):
        self.running = True
        self.consumer = None

    def start(self):
        """启动 Worker"""
        # 初始化连接
        RedisUtil.RedisUtil.Init()
        self.consumer = KafkaModule.create_consumer()

        # 注册信号处理，支持 graceful shutdown
        signal.signal(signal.SIGINT, self._shutdown)
        signal.signal(signal.SIGTERM, self._shutdown)

        logger.info("CacheSyncWorker 启动，等待消息...")
        try:
            for message in self.consumer:
                if not self.running:
                    break
                self._process_event(message.value)
        except Exception as e:
            logger.error(f"CacheSyncWorker 异常: {e}")
        finally:
            self.stop()

    def stop(self):
        """停止 Worker"""
        self.running = False
        if self.consumer:
            self.consumer.close()
            logger.info("CacheSyncWorker 已停止")

    def _shutdown(self, signum, frame):
        """信号处理：优雅关闭"""
        logger.info(f"收到信号 {signum}，准备关闭...")
        self.running = False

    def _process_event(self, event):
        """
        处理单个变更事件

        Args:
            event: dict, Kafka 消息体
        """
        action = event.get('action', 'update')
        lift_id = event.get('lift_id', '')

        if not lift_id:
            logger.warning(f"事件缺少 lift_id: {event}")
            return

        if action == 'update':
            self._handle_update(event)
        elif action == 'batch_refresh':
            self._handle_batch_refresh(event)
        else:
            logger.warning(f"未知事件类型: {action}")

    def _handle_update(self, event):
        """处理单条更新事件"""
        lift_id = event['lift_id']
        data = event.get('data', {})
        cache_key = f"elevator:{lift_id}:status"

        # 从事件数据中提取状态字段
        status = {
            'result_id': str(data.get('result_id', '')),
            'lift_id': lift_id,
            'floor_id': str(data.get('floor_id', '')),
            'last_status': str(data.get('last_status', '')),
            'period_start': str(data.get('period_start', '')),
            'period_end': str(data.get('period_end', '')),
            'post_time': str(data.get('post_time', '')),
            'is_reset': str(data.get('is_reset', '0'))
        }

        RedisUtil.RedisUtil.set_status_with_ttl(cache_key, status, CACHE_TTL)
        logger.debug(f"缓存更新: {cache_key}")

    def _handle_batch_refresh(self, event):
        """处理批量刷新事件"""
        lift_id = event['lift_id']
        cache_key = f"elevator:{lift_id}:status"

        # 批量导入后删除缓存，下次读取时自动从 MongoDB 回填
        RedisUtil.RedisUtil.delete_key(cache_key)
        logger.info(f"批量刷新：删除缓存 {cache_key}")


def main():
    worker = CacheSyncWorker()
    worker.start()


if __name__ == '__main__':
    main()
