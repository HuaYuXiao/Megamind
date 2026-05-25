# -*- coding: utf-8 -*-
"""
MongoDB 数据访问层 — 电梯设备元数据与时序数据
"""
import logging
import pymongo
import ConstantUtil

logger = logging.getLogger(__name__)


class MongodbModule(object):

    DB_NAME = "db_xgdt"
    monClient = None

    @staticmethod
    def Init():
        """初始化 MongoDB 连接（幂等）"""
        if MongodbModule.monClient is not None:
            return
        MongodbModule.monClient = pymongo.MongoClient(
            "mongodb://" + ConstantUtil.ConstantModule.mongoIP + "/"
        )
        admindb = MongodbModule.monClient["admin"]
        admindb.authenticate(
            ConstantUtil.ConstantModule.mongoUser,
            ConstantUtil.ConstantModule.mongoPassword
        )

    @staticmethod
    def findElevator(liftId):
        """查询电梯设备信息"""
        db = MongodbModule.monClient[MongodbModule.DB_NAME]
        return db.elevators.find_one({"_id": liftId})

    @staticmethod
    def findSensorPoints(elevatorId, deviceType, measurementTypeIds):
        """查询测点列表"""
        db = MongodbModule.monClient[MongodbModule.DB_NAME]
        intIds = [int(x) for x in measurementTypeIds]
        cursor = db.sensor_points.find({
            "elevator_id": elevatorId,
            "device_type": deviceType,
            "measurement_type_id": {"$in": intIds}
        }).sort("sort", 1)
        return [doc["_id"] for doc in cursor]

    @staticmethod
    def findTimeSeries(pointIds, startTime, endTime):
        """查询时序数据"""
        db = MongodbModule.monClient[MongodbModule.DB_NAME]
        cursor = db.sensor_data.find({
            "meta.point_id": {"$in": pointIds},
            "ts": {"$gte": startTime, "$lte": endTime}
        }).sort("ts", 1)
        results = {}
        for doc in cursor:
            ts = doc["ts"]
            ts_key = ts.strftime("%Y%m%d%H%M%S") + "%03d" % (ts.microsecond // 1000)
            results.setdefault(ts_key, {})[doc["meta"]["point_id"]] = doc["value"]
        return results

    @staticmethod
    def insert_sensor_data(data_point):
        """
        写入传感器数据并发布变更事件到 Kafka

        Args:
            data_point: dict, 传感器数据文档，需包含 meta.lift_id 和 ts 字段

        Returns:
            InsertOneResult 或 None（写入失败时）
        """
        try:
            db = MongodbModule.monClient[MongodbModule.DB_NAME]
            result = db.sensor_data.insert_one(data_point)

            # 异步发布变更事件到 Kafka
            try:
                from KafkaUtil import KafkaModule
                lift_id = data_point.get('meta', {}).get('lift_id', '')
                KafkaModule.send_event({
                    'lift_id': lift_id,
                    'action': 'update',
                    'ts': str(data_point.get('ts', '')),
                    'data': data_point
                })
            except Exception as e:
                # Kafka 故障不影响数据写入，缓存靠 TTL 兜底
                logger.warning(f"Kafka 事件发布失败: {e}")

            return result
        except Exception as e:
            logger.error(f"MongoDB insert_sensor_data 失败: {e}")
            return None

    @staticmethod
    def find_latest_status(lift_id):
        """
        查询电梯最新状态（用于一致性对账）

        Args:
            lift_id: 电梯 ID

        Returns:
            dict 或 None
        """
        try:
            db = MongodbModule.monClient[MongodbModule.DB_NAME]
            return db.sensor_data.find_one(
                {"meta.lift_id": lift_id},
                sort=[("ts", -1)]
            )
        except Exception as e:
            logger.error(f"MongoDB find_latest_status 失败: lift_id={lift_id}, error={e}")
            return None

    @staticmethod
    def batch_insert_sensor_data(records):
        """
        批量写入传感器数据并发布变更事件

        Args:
            records: list[dict], 传感器数据文档列表

        Returns:
            BulkWriteResult 或 None
        """
        try:
            db = MongodbModule.monClient[MongodbModule.DB_NAME]
            result = db.sensor_data.insert_many(records, ordered=False)

            # 收集涉及的 lift_id 集合，批量发布变更事件
            affected_lifts = set()
            for record in records:
                lift_id = record.get('meta', {}).get('lift_id', '')
                if lift_id:
                    affected_lifts.add(lift_id)

            try:
                from KafkaUtil import KafkaModule
                for lift_id in affected_lifts:
                    KafkaModule.send_event({
                        'lift_id': lift_id,
                        'action': 'batch_refresh',
                        'count': len(records)
                    })
            except Exception as e:
                logger.warning(f"Kafka 批量事件发布失败: {e}")

            return result
        except Exception as e:
            logger.error(f"MongoDB batch_insert_sensor_data 失败: {e}")
            return None
