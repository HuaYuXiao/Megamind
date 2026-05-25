# -*- coding: utf-8 -*-
"""
Kafka 消息中间件 — 生产者/消费者管理
"""
import json
import logging
from kafka import KafkaProducer, KafkaConsumer
from kafka.errors import KafkaError
import ConstantUtil

logger = logging.getLogger(__name__)


class KafkaModule(object):
    """Kafka 生产者单例"""

    producer = None

    @staticmethod
    def Init():
        """初始化 Kafka 生产者（幂等）"""
        if KafkaModule.producer is not None:
            return
        try:
            KafkaModule.producer = KafkaProducer(
                bootstrap_servers=ConstantUtil.ConstantModule.kafkaBootstrapServers,
                value_serializer=lambda v: json.dumps(v, default=str).encode('utf-8'),
                acks='all',  # 确保消息写入所有副本
                retries=3,
                max_in_flight_requests_per_connection=1  # 保证消息顺序
            )
            logger.info("Kafka 生产者初始化成功")
        except Exception as e:
            logger.error(f"Kafka 生产者初始化失败: {e}")
            raise

    @staticmethod
    def send_event(event, topic=None):
        """
        发送变更事件到 Kafka

        Args:
            event: dict, 事件数据
            topic: str, 目标 topic，默认使用配置中的 topic
        """
        if KafkaModule.producer is None:
            KafkaModule.Init()

        target_topic = topic or ConstantUtil.ConstantModule.kafkaTopic
        try:
            future = KafkaModule.producer.send(target_topic, value=event)
            future.add_callback(lambda metadata: logger.debug(
                f"消息发送成功: topic={metadata.topic}, partition={metadata.partition}, offset={metadata.offset}"
            ))
            future.add_errback(lambda e: logger.error(f"消息发送失败: {e}"))
        except KafkaError as e:
            logger.error(f"Kafka send_event 失败: {e}")

    @staticmethod
    def flush():
        """刷新生产者缓冲区"""
        if KafkaModule.producer is not None:
            KafkaModule.producer.flush()

    @staticmethod
    def close():
        """关闭生产者"""
        if KafkaModule.producer is not None:
            KafkaModule.producer.flush()
            KafkaModule.producer.close()
            KafkaModule.producer = None
            logger.info("Kafka 生产者已关闭")

    @staticmethod
    def create_consumer(topic=None, group_id=None):
        """
        创建 Kafka 消费者

        Args:
            topic: str, 消费的 topic
            group_id: str, 消费者组 ID

        Returns:
            KafkaConsumer 实例
        """
        target_topic = topic or ConstantUtil.ConstantModule.kafkaTopic
        target_group = group_id or ConstantUtil.ConstantModule.kafkaGroupId
        try:
            consumer = KafkaConsumer(
                target_topic,
                bootstrap_servers=ConstantUtil.ConstantModule.kafkaBootstrapServers,
                group_id=target_group,
                auto_offset_reset='latest',
                enable_auto_commit=True,
                value_deserializer=lambda v: json.loads(v.decode('utf-8'))
            )
            logger.info(f"Kafka 消费者创建成功: topic={target_topic}, group={target_group}")
            return consumer
        except Exception as e:
            logger.error(f"Kafka 消费者创建失败: {e}")
            raise
