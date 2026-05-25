# -*- coding: utf-8 -*-
"""
配置文件加载器 — 从 config.txt 读取数据库连接参数
"""
import os


class ConstantModule:
    # MongoDB
    mongoIP = ''
    mongoUser = ''
    mongoPassword = ''

    # Redis
    redisIP = ''
    redisPort = 6379
    redisDB = 1
    redisPassword = ''

    # Kafka
    kafkaBootstrapServers = ''
    kafkaTopic = 'elevator_status_change'
    kafkaGroupId = 'cache_sync_group'

    _loaded = False

    @staticmethod
    def load():
        """从 config.txt 加载配置，仅加载一次"""
        if ConstantModule._loaded:
            return

        config_path = os.path.join(os.path.dirname(__file__), 'config.txt')
        config = {}

        with open(config_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' in line:
                    key, value = line.split('=', 1)
                    config[key.strip()] = value.strip()

        # MongoDB
        ConstantModule.mongoIP = config.get('mongo_ip', 'localhost:27017')
        ConstantModule.mongoUser = config.get('mongo_user', '')
        ConstantModule.mongoPassword = config.get('mongo_password', '')

        # Redis
        ConstantModule.redisIP = config.get('redis_ip', 'localhost')
        ConstantModule.redisPort = int(config.get('redis_port', '6379'))
        ConstantModule.redisDB = int(config.get('redis_db', '1'))
        ConstantModule.redisPassword = config.get('redis_password', '')

        # Kafka
        ConstantModule.kafkaBootstrapServers = config.get('kafka_bootstrap_servers', 'localhost:9092')
        ConstantModule.kafkaTopic = config.get('kafka_topic', 'elevator_status_change')
        ConstantModule.kafkaGroupId = config.get('kafka_group_id', 'cache_sync_group')

        ConstantModule._loaded = True


# 模块加载时自动读取配置
ConstantModule.load()
