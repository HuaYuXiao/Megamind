import pymongo
import ConstantUtil

class MongodbModule(object):

    DB_NAME = "db_xgdt"
    monClient = None

    @staticmethod
    def Init():
        if MongodbModule.monClient is not None:
            return
        MongodbModule.monClient = pymongo.MongoClient("mongodb://"+ConstantUtil.ConstantModule.mongoIP+"/")
        admindb = MongodbModule.monClient["admin"]
        admindb.authenticate(ConstantUtil.ConstantModule.mongoUser,ConstantUtil.ConstantModule.mongoPassword)

    @staticmethod
    def findElevator(liftId):
        db = MongodbModule.monClient[MongodbModule.DB_NAME]
        return db.elevators.find_one({"_id": liftId})

    @staticmethod
    def findSensorPoints(elevatorId, deviceType, measurementTypeIds):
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
