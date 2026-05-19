# MongoDB 设计文档

## 为什么选择 MongoDB

电梯电流时序数据的特征是数据维度单一、高写入吞吐量、时序关联性强。MongoDB 的 BSON 文档模型天然适配这类场景：

1. **文档模型灵活**：单条采样数据可直接封装为一个文档，无需预定义 schema
2. **批量写入高效**：WiredTiger 存储引擎支持 bulkWrite 批量写入、写缓存优化
3. **原生时序支持**：MongoDB 5.0+ 的 `timeseries` Collection 自动做桶聚合和压缩，大幅降低存储开销

---

## 数据库设计

### 数据库

固定使用 `db_xgdt`，所有 Collection 均在此数据库下。

### Collection 总览

| Collection | 用途 | 数据量级 | 变更频率 |
|------------|------|----------|----------|
| `elevators` | 电梯设备元数据 | ~25 条 | 极低（设备安装后基本不变） |
| `sensor_points` | 传感器测点配置 | ~350 条（25 台 × 14 点） | 极低 |
| `sensor_data` | 时序采样数据（原生 timeseries） | 180 亿条 | 高频写入 |

---

### 元数据 Collection：`elevators`

存储电梯设备的基本信息：

```json
{
  "_id": 541434160882,
  "name": "Lift-01",
  "station_no": 1001,
  "station_name": "EMSD HQ",
  "module_name": "QEBL8",
  "device_type": "dt"
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| `_id` | long | 设备 ID |
| `name` | string | 设备名称 |
| `station_no` | int | 站点编号 |
| `station_name` | string | 站点名称 |
| `module_name` | string | 运行模块标识，用于动态加载分析模块 |
| `device_type` | string | 设备类型，固定为 `"dt"` |

### 元数据 Collection：`sensor_points`

存储每台电梯的传感器测点配置：

```json
{
  "_id": 962712300012,
  "elevator_id": 541434160882,
  "station_no": 1001,
  "device_type": "current",
  "measurement_type_id": 962712300012,
  "farm_term_no": "xxx",
  "sort": 1
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| `_id` | long | 测点 ID |
| `elevator_id` | long | 所属电梯 ID，关联 `elevators._id` |
| `station_no` | int | 站点编号（冗余自 elevator，便于独立查询） |
| `device_type` | string | 传感器设备类型：`current`（电流）或 `distance`（距离） |
| `measurement_type_id` | long | 测量类型 ID |
| `farm_term_no` | string | 农场终端编号 |
| `sort` | int | 排序序号 |

```python
db.sensor_points.createIndex({"elevator_id": 1, "device_type": 1, "sort": 1})
```

---

### 时序数据 Collection：`sensor_data`（原生 timeseries）

使用 MongoDB 5.0+ 原生 timeseries Collection，自动进行桶聚合和压缩：

```python
db.create_collection(
    "sensor_data",
    timeseries={
        "timeField": "ts",
        "metaField": "meta",
        "granularity": "seconds"
    }
)
```

每个文档对应一个传感器测点在一个采样时间点上的读数：

```json
{
  "ts": ISODate("2023-04-11T22:15:56.050Z"),
  "meta": {
    "elevator_id": 541434160882,
    "point_id": 962712300012
  },
  "value": 10.5
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| `ts` | datetime | 采样时间戳（`timeField`） |
| `meta.elevator_id` | long | 所属电梯 ID（`metaField`） |
| `meta.point_id` | long | 测点 ID，关联 `sensor_points._id` |
| `value` | double | 采样值（电流 A 或距离 m） |

```python
db.sensor_data.createIndex({"meta.elevator_id": 1, "meta.point_id": 1, "ts": 1})
```

#### 与旧方案（`data_YYYYMM`）的对比

| 维度 | 旧方案：`data_YYYYMM` 复合 `_id` | 新方案：`sensor_data` timeseries |
|------|----------------------------------|----------------------------------|
| 文档结构 | `{"_id": "ts_pointId", "value": 10.5}` | `{"ts": ISODate, "meta": {...}, "value": 10.5}` |
| 按月分 Collection | 手动管理 `data_202304` | 自动管理，单 Collection |
| 存储效率 | 每文档 ~60B（`_id` 字符串开销大） | 自动桶聚合 + 压缩，5-10x 节省 |
| 查询方式 | 构造完整 `_id` 列表 | 标准时间范围 + 元数据过滤 |
| 过期清理 | 手动删除 Collection | TTL 索引自动清理 |

---

## 测点体系

测点来源通过 `sensor_points` Collection 查询，关联两种设备类型：

| 设备类型 | 说明 | 测点数量 |
|----------|------|----------|
| `current`（电流传感器） | 采集 Motor/Brake/Safety/Door 等电流信号 | 13 个测点 |
| `distance`（距离传感器） | 采集 Distance 位移信号 | 1 个测点 |

测点 ID 列表：

```python
meansObj = {
    'current': ['962712300012', '962712300013', ..., '962712300027'],
    'distance': ['962712300019']
}
```

最终组装到 DataFrame 的列顺序由 `TITLES` 决定：

```python
TITLES = ['Time', 'Motor', 'Brake', 'Safety', 'Door',
          'Resv-1', 'Resv-2', 'Resv-3',
          'FFT-Motor Freq', 'FFT-Motor Mag',
          'FFT-Resv1 Freq', 'FFT-Resv1 Mag',
          'FFT-Resv2 Freq', 'FFT-Resv2 Mag',
          'Distance']
```

---

## 查询模式

### 按时间范围 + 测点查询

```python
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
```

- 使用标准时间范围查询（`$gte` / `$lte`），无需构造复合 `_id`
- `$in` 操作符同时查询多个测点，单次请求覆盖所有 14 个测点
- 返回结果以时间戳字符串为 key、测点 ID 为二级 key 的嵌套 dict
- 典型查询窗口：65 秒，返回约 18,200 条记录（1,300 时间点 × 14 测点）

### 查询流程

```python
# 1. 确定时间范围
startTime = datetime.strptime(times[0], "%Y%m%d%H%M%S%f")
endTime = datetime.strptime(times[-1], "%Y%m%d%H%M%S%f")

# 2. 单次查询所有测点
mondata = MongoUtil.MongodbModule.findTimeSeries(points, startTime, endTime)

# 3. 按测点组装 DataFrame
for index, point in enumerate(points):
    for time in times:
        ts_data = mondata.get(time)
        value = ts_data.get(point, np.nan) if ts_data else np.nan
```

---

## 数据流向总览

```
传感器硬件 → RMU 采集 → Kafka → (外部消费者写入 MongoDB)
                                      ↓
                        MongoDB (db_xgdt)
                        ├── elevators (设备元数据)
                        ├── sensor_points (测点配置)
                        └── sensor_data (原生 timeseries，180 亿条)
                              ↓
         utils_OnlineTest.Load_Build_DataFrame()
         1. findElevator(Lift_ID)                    → 获取设备信息 + 模块名
         2. findSensorPoints(...)                     → 获取测点 ID 列表
         3. findTimeSeries(points, startTime, endTime) → 获取时序数据
                              ↓
         pandas DataFrame (Time, Motor, Brake, Safety, Door, Distance, ...)
                              ↓
         分段 (CarSeg/DoorSeg) → 卡尔曼滤波 → CAE 异常检测 → Redis 状态更新
```

所有数据（元数据 + 时序数据）统一存储在 MongoDB 中，通过测点 ID（`sensor_points._id` ↔ `sensor_data.meta.point_id`）关联。

---

## 性能考量

1. **原生 timeseries 自动优化**：MongoDB 自动将同一测点的连续时间点合并为桶文档，减少文档数量和索引大小
2. **自动压缩**：时序数据压缩率可达 5-10x，显著降低存储成本
3. **复合索引**：`{meta.elevator_id, meta.point_id, ts}` 索引支持高效的多维查询
4. **单次批量查询**：一次 `find` 调用覆盖所有测点和完整时间窗口，避免 N+1 网络往返
5. **自动过期**：可通过 TTL 索引自动清理过期数据，无需手动管理 Collection 生命周期
