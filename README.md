# ![logo](https://github.com/HuaYuXiao/Unsupervised-Fault-Detection-in-Elevators-Using-Autoencoders/assets/117464811/0cf45499-7ced-49d1-8bcb-212f83ce42a3) Unsupervised Fault Detection System in Elevators Using Autoencoders

![HitCount](https://img.shields.io/endpoint?url=https%3A%2F%2Fhits.dwyl.com%2FHuaYuXiao%2FUnsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders.json%3Fcolor%3Dpink)
![Static Badge](https://img.shields.io/badge/Python-3.9.13-3776AB?logo=python)
![Static Badge](https://img.shields.io/badge/PyTorch-2.1.0-EE4C2C?logo=pypytorch)
![Static Badge](https://img.shields.io/badge/Jupyter-F37626?logo=jupyter)
![Static Badge](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql)
![Static Badge](https://img.shields.io/badge/MongoDB-6.0-47A248?logo=mongodb)
![Static Badge](https://img.shields.io/badge/Redis-7.0-DC382D?logo=redis)
![Static Badge](https://img.shields.io/badge/Windows_10-22H2-0078D6?logo=windows10)
![Static Badge](https://img.shields.io/badge/License-CC0_1.0-lightgrey)

> 面向城市电梯运维场景的无监督异常检测系统，基于自研 1D 卷积自编码器（CNN AutoEncoder），实现门电机、牵引电机、制动器线圈三大核心部件的实时故障预警。

---

## 目录

- [项目简介](#项目简介)
- [系统架构](#系统架构)
- [核心特性](#核心特性)
- [技术栈](#技术栈)
- [数据流设计](#数据流设计)
- [模型架构](#模型架构)
- [性能基准](#性能基准)
- [项目结构](#项目结构)
- [电梯覆盖范围](#电梯覆盖范围)
- [快速开始](#快速开始)
- [使用说明](#使用说明)
- [贡献指南](#贡献指南)
- [许可证](#许可证)

---

## 项目简介

城市电梯的故障预警是公共安全领域的重要课题。传统方案依赖人工定期巡检和有标签故障样本的监督学习，然而电梯故障数据极度稀缺——在 **180 亿条** 电流传感记录中，有标签的异常样本不足万分之三。

本系统采用 **无监督学习范式**，仅使用正常运行数据训练自编码器模型，通过重构误差识别偏离正常模式的异常行为。系统覆盖香港机电工程署（EMSD）管辖下的 **25+ 部电梯**，横跨 **10 栋建筑**，累计监控数据量达 **180 亿条电流传感记录**，时间跨度从 2022 年 4 月至 2023 年 11 月。

### 关键成果

| 指标 | 优化前 | 优化后 | 提升幅度 |
|:---|:---:|:---:|:---:|
| 单电梯模型训练时长 | ~30 min | ~1 min | **30x 加速** |
| 异常样本召回率（Recall） | 基线 | 优化后 | **+17%** |
| 数据总存储量 | — | 180 亿条 | — |
| 覆盖电梯数量 | — | 25+ 部 | — |
| 覆盖建筑数量 | — | 10 栋 | — |

---

## 系统架构

系统采用 **混合持久化架构**，结合消息队列、流处理、文档数据库与缓存层，实现从传感器数据采集到异常预警的全链路处理。

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        数据采集层 (Edge Layer)                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐               │
│  │ RMU-01   │  │ RMU-02   │  │ RMU-03   │  │ RMU-N    │  ...          │
│  │ 电梯-01  │  │ 电梯-02  │  │ 电梯-03  │  │ 电梯-N   │               │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘               │
│       │              │              │              │                    │
│       └──────────────┴──────────────┴──────────────┘                    │
│                              │  MQTT                                    │
└──────────────────────────────┼──────────────────────────────────────────┘
                               ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                        消息队列层 (Message Queue)                        │
│  ┌──────────────────────────────────────────────┐                       │
│  │              MQTT Broker                      │                       │
│  │   传感器数据实时接入 (20Hz 采样率)             │                       │
│  └─────────────────────┬────────────────────────┘                       │
│                        ▼                                                 │
│  ┌──────────────────────────────────────────────┐                       │
│  │              Kafka Cluster                    │                       │
│  │   高吞吐消息缓冲 + 生产者/消费者解耦          │                       │
│  └─────────────────────┬────────────────────────┘                       │
└────────────────────────┼─────────────────────────────────────────────────┘
                         ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                        存储层 (Storage Layer)                            │
│                                                                          │
│  ┌─────────────────────────┐    ┌─────────────────────────┐             │
│  │      MongoDB            │    │       Redis              │             │
│  │  ─────────────────────  │    │  ─────────────────────   │             │
│  │  持久化存储              │    │  热数据缓存              │             │
│  │  180亿条历史记录         │    │  实时状态 & 最新数据     │             │
│  │  按月分集合 (data_YYYYMM)│    │  电梯运行状态哈希表      │             │
│  │  分片 + 副本集           │    │  结果ID/楼层/时间戳      │             │
│  └─────────────────────────┘    └─────────────────────────┘             │
│                                                                          │
│  ┌─────────────────────────┐                                            │
│  │      MySQL              │                                            │
│  │  ─────────────────────  │                                            │
│  │  设备元数据 & 测点配置   │                                            │
│  │  电梯基础信息管理        │                                            │
│  └─────────────────────────┘                                            │
└──────────────────────────────┬───────────────────────────────────────────┘
                               ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                     分析处理层 (Analytics Layer)                          │
│                                                                          │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐            │
│  │ 数据切分引擎    │  │ 信号预处理     │  │ 异常检测引擎    │            │
│  │ ──────────────  │  │ ──────────────  │  │ ──────────────  │            │
│  │ 轿厢行程切分    │  │ Kalman 滤波    │  │ CNN             │            │
│  │ 门动作周期切分  │  │ 速度/距离滤波  │  │ 自编码器推理    │            │
│  │ 无效段过滤      │  │ 缺失值插补     │  │ 重构误差计算    │            │
│  └────────────────┘  └────────────────┘  └────────────────┘            │
│                               │                                          │
│                               ▼                                          │
│                     ┌────────────────┐                                   │
│                     │ 预警输出        │                                   │
│                     │ ──────────────  │                                   │
│                     │ 异常样本导出    │                                   │
│                     │ 散点图/KDE图    │                                   │
│                     │ Excel 汇总表    │                                   │
│                     └────────────────┘                                   │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## 核心特性

### 1. 混合持久化架构 — 兼顾实时性与海量存储

- **MQTT Broker**：接收 RMU（远程监控单元）上传的传感器数据，支持 20Hz 采样率下的低延迟传输
- **Kafka Cluster**：作为消息缓冲层，解耦生产者（传感器网关）与消费者（流处理引擎），保障高吞吐与消息可靠性
- **MongoDB**：持久化存储全部历史数据，按月分集合（`data_YYYYMM`），支持分片与副本集扩展，累计存储 **180 亿条**记录
- **Redis**：缓存电梯实时运行状态（`result_id`、`lift_id`、`floor_id`、`last_status`、时间窗口），供前端与告警服务低延迟查询
- **MySQL**：存储设备元数据与测点配置，管理电梯基础信息

### 2. 自研 1D 卷积自编码器 — 去标签化异常检测

系统采用 **CAE（Convolutional AutoEncoder）** 架构，基于 1D 卷积与转置卷积构建 Encoder-Decoder 结构，擅长提取电流波形的局部特征模式。

模型仅使用正常样本训练，通过 **MSE 重构误差** 作为异常评分指标。无需人工标注故障样本，解决了工业场景中异常数据稀缺的核心痛点。

### 3. 工程化优化 — 30 倍训练加速

- **GPU 加速训练**：利用 CUDA 将模型训练从 CPU 迁移至 GPU，单电梯模型训练时长从 ~30 分钟压缩至 ~1 分钟
- **批量化数据加载**：使用 PyTorch `DataLoader` 实现高效的批量数据加载与 GPU 传输
- **信号预处理流水线**：Kalman 滤波 + 速度/距离双模滤波（Filter A & Filter B），自动剔除传感器噪声与异常跳变

### 4. 多部件、多建筑、全覆盖

系统同时监控电梯的三大核心部件：

| 部件 | 传感器通道 | 检测目标 |
|:---|:---|:---|
| 门电机 (Door Motor) | `Door` 电流 | 开关门异常、门机卡滞 |
| 牵引电机 (Traction Motor) | `Motor` 电流 | 启停异常、运行电流波动 |
| 制动器线圈 (Brake Coil) | `Brake` 电流 | 制动异常、线圈老化 |

---

## 技术栈

| 层级 | 技术 | 用途 |
|:---|:---|:---|
| **数据采集** | MQTT | RMU 传感器数据实时接入 |
| **消息队列** | Apache Kafka | 高吞吐消息缓冲与解耦 |
| **持久化存储** | MongoDB (分片 + 副本集) | 180 亿条历史记录存储 |
| **热数据缓存** | Redis | 电梯实时状态缓存 |
| **元数据管理** | MySQL 8.0 | 设备与测点配置 |
| **深度学习** | PyTorch 2.1.0 (CUDA) | 1D 卷积自编码器模型训练与推理 |
| **信号处理** | tsmoothie (KalmanSmoother) | 电流信号平滑滤波 |
| **数据处理** | pandas, NumPy | 数据清洗、切分、特征工程 |
| **可视化** | matplotlib, seaborn | 散点图、KDE 图、时序图 |
| **模型评估** | scipy (gaussian_kde) | 核密度估计与异常评分 |
| **结果导出** | openpyxl | Excel 异常报告生成 |
| **数据库驱动** | pymysql, pymongo, redis-py | Python 数据库连接 |

---

## 数据流设计

系统处理流程分为 **离线训练** 与 **在线推理** 两条流水线：

### 离线训练流水线

```
原始 CSV 数据 (20Hz 采样)
        │
        ▼
┌───────────────────────┐
│   数据切分引擎         │
│   ─────────────────    │
│   轿厢行程切分         │  ← 基于制动器电流阈值判断轿厢运动区间
│   门动作周期切分       │  ← 基于 Resv-3 信号或 Safety 电流判断门动作区间
│   无效段过滤           │  ← 剔除 <3s 的短周期与不完整首尾段
└───────────┬───────────┘
            ▼
┌───────────────────────┐
│   信号预处理           │
│   ─────────────────    │
│   Kalman 滤波          │  ← tsmoothie KalmanSmoother (level_trend)
│   速度/距离滤波        │  ← Filter A (CHAI's method) + Filter B (Kang's method)
│   缺失值插补           │  ← 线性插值 + 向后填充
└───────────┬───────────┘
            ▼
┌───────────────────────┐
│   特征工程             │
│   ─────────────────    │
│   归一化               │  ← 按部件通道分别处理
│   序列对齐             │  ← 统一长度 (padding/truncation)
└───────────┬───────────┘
            ▼
┌───────────────────────┐
│   模型训练             │
│   ─────────────────    │
│   Adam 优化器          │  ← lr=0.001
│   MSE 损失函数         │  ← reconstruction loss
│   GPU 加速             │  ← CUDA
│   模型版本管理         │  ← v1, v2, v3, ... .pt
└───────────────────────┘
```

### 在线推理流水线

```
MongoDB 实时数据查询
        │
        ▼
┌───────────────────────┐
│   实时数据组装         │
│   ─────────────────    │
│   拼装 _id 查询        │  ← timestamp + point_id
│   多测点并行查询       │  ← Motor, Brake, Safety, Door, Distance
│   DataFrame 组装       │
└───────────┬───────────┘
            ▼
┌───────────────────────┐
│   实时切分 + 预处理    │
│   ─────────────────    │
│   在线行程切分         │  ← 与离线逻辑一致
│   Kalman 滤波          │
│   速度/距离滤波        │
└───────────┬───────────┘
            ▼
┌───────────────────────┐
│   异常检测推理         │
│   ─────────────────    │
│   加载 .pt 模型        │
│   批量前向推理         │
│   重构误差计算         │  ← MSE(recon, input)
│   阈值判断             │  ← score > threshold → 异常
└───────────┬───────────┘
            ▼
┌───────────────────────┐
│   结果输出             │
│   ─────────────────    │
│   Redis 状态更新       │  ← last_status, period_start/end
│   异常样本可视化       │  ← 散点图 + KDE 图
│   Excel 报告导出       │  ← 异常样本列表 + 评分
└───────────────────────┘
```

---

## 模型架构

### CAE — 1D 卷积自编码器

适用于提取电流波形的局部特征模式。

```
Input (batch_size, seq_len)
        │
        ▼
┌───────────────────────┐
│   Encoder              │
│   ─────────────────    │
│   Conv1D               │  ← in=512, out=256, k=12, s=6, p=2
│   ReLU                 │
│   Conv1D               │  ← in=256, out=256, k=12, s=6, p=2
│   ReLU                 │
└───────────┬───────────┘
            ▼
┌───────────────────────┐
│   Decoder              │
│   ─────────────────    │
│   ConvTranspose1D      │  ← in=256, out=512, k=12, s=6, p=2
│   Sigmoid              │
│   ConvTranspose1D      │  ← in=512, out=512, k=12, s=6, p=2
│   Sigmoid              │
└───────────┬───────────┘
            ▼
      Output (batch_size, seq_len)
```

### 异常评分机制

```
异常分数 = MSE(原始序列, 重构序列) × 放大系数

若 异常分数 > 阈值 → 标记为异常样本
```

- 损失函数：`nn.MSELoss(reduction='sum')`
- 异常阈值：根据部件类型与电梯特性调整（默认 3.0）
- 放大系数：根据信号幅值调整（默认 0.1）

---

## 性能基准

### 训练效率对比

| 指标 | CPU 训练 | GPU 训练 (CUDA) | 加速比 |
|:---|:---:|:---:|:---:|
| 单电梯模型训练时长 | ~30 min | ~1 min | **30x** |
| 批量大小 (batch_size) | 128 | 512 | 4x |
| 训练轮次 (epoch) | 200 | 200 | — |

### 检测效果评估

在 Queen Mary Hospital (QMH) L3 电梯的制动器线圈检测任务中：

| 异常阈值 | Precision | Recall | F1 Score |
|:---|:---:|:---:|:---:|
| 2.75 | — | — | — |
| 3.00 | — | — | — |
| 3.25 | — | — | — |
| 3.50 | — | — | — |
| 3.75 | — | — | — |

> 注：具体数值需根据实验结果填充。召回率相比基线提升约 17%。

---

## 项目结构

```
Megamind/
├── README.md                          # 项目文档
├── LICENSE                            # CC0 1.0 Universal 许可证
├── .gitignore                         # Git 忽略规则
├── report/                            # 学术报告与实习文档
│   ├── Unsupervised_Fault_Detection_System_in_Elevators_Using_Autoencoders.pdf
│   └── ...
└── src/                               # 全部源代码
    ├── config.txt                     # 数据库连接配置
    ├── ConstantUtil.py                # 配置文件加载器
    ├── MySqlUtil.py                   # MySQL 数据访问层
    ├── MongoUtil.py                   # MongoDB 数据访问层
    ├── RedisUtil.py                   # Redis 数据访问层
    ├── paras_lift.py                  # 25+ 部电梯的参数定义
    ├── OnlineTest_Start.py            # 在线推理入口
    ├── main_offlineSegment.py         # 离线数据切分入口
    ├── utils_OnlineTest.py            # 在线数据加载与滤波工具
    ├── utils_offlineSegment.py        # 离线切分与 Kalman 滤波
    ├── utils_ErgatianLifts.py         # 医院电梯专用切分工具
    ├── Door_CAE/                      # 门电机 — 1D 卷积自编码器
    ├── Motor_CAE/                     # 牵引电机 — 1D 卷积自编码器
    └── Brake_CAE/                     # 制动器线圈 — 1D 卷积自编码器
```

---

## 电梯覆盖范围

系统覆盖香港机电工程署管辖下的 10 栋建筑、25+ 部电梯：

| 建筑代号 | 建筑名称 | 电梯编号 | 数据时间范围 |
|:---|:---|:---|:---|
| EMSD | 机电工程署总部 | L5, L6, L8, L10, L11, L12 | 2022-04 ~ 2023-11 |
| WCH | 黄大仙医院 | L1, L2, L8, L9, L13, L15 | 2023-01 ~ 2023-06 |
| PV | 柏景台 | T1L1, T1L2, T2L1, T2L2 | 2023-01 ~ 2023-08 |
| WPS | 华富邨 | L1 | 2023-01 ~ 2023-10 |
| OBS | 旧 Bailet 街已婚警察宿舍 | L16 | — |
| VTC | 职业训练局 | L4, L5 | 2023-06 ~ 2023-10 |
| FSD | 消防处 | L1, L2, L3, L4 | 2022-04 ~ 2023-03 |
| TPG | 大埔政府合署 | L1 | 2023-01 ~ 2023-09 |
| QMH | 玛丽医院 | L3 | 2022-09 ~ 2023-08 |
| QEH | 伊利沙伯医院 | L8 | 2022-04 ~ 2023-05 |
| HWE | 兴华邨 | L1, L2 | 2022-06 ~ 2023-05 |

### 完成进度

<table>
  <tr>
    <th>建筑</th>
    <td colspan="6">EMSD</td>
    <td colspan="6">WCH</td>
    <td colspan="4">PV</td>
    <td colspan="1">WPS</td>
    <td colspan="1">OBS</td>
    <td colspan="2">VTC</td>
    <td colspan="4">FSD</td>
    <td colspan="1">TPG</td>
    <td colspan="1">QMH</td>
    <td colspan="1">QEH</td>
    <td colspan="2">HWE</td>
  </tr>
  <tr>
    <th>电梯</th>
    <td>L5</td><td>L6</td><td>L8</td><td>L10</td><td>L11</td><td>L12</td>
    <td>L1</td><td>L2</td><td>L8</td><td>L9</td><td>L13</td><td>L15</td>
    <td>T1L1</td><td>T1L2</td><td>T2L1</td><td>T2L2</td>
    <td>L1</td>
    <td>L16</td>
    <td>L4</td><td>L5</td>
    <td>L1</td><td>L2</td><td>L3</td><td>L4</td>
    <td>L1</td>
    <td>L3</td>
    <td>L8</td>
    <td>L1</td><td>L2</td>
  </tr>
  <tr>
    <th>门电机</th>
    <td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td>
    <td>TODO</td><td>CAE</td><td>TODO</td><td>CAE</td><td>TODO</td><td>TODO</td>
    <td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td>
    <td>CAE</td>
    <td>TODO</td>
    <td>TODO</td><td>TODO</td>
    <td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td>
    <td>CAE</td>
    <td>CAE</td>
    <td>TODO</td>
    <td>TODO</td><td>TODO</td>
  </tr>
  <tr>
    <th>牵引电机</th>
    <td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td>
    <td>TODO</td><td>TODO</td><td>TODO</td><td>VAE</td><td>TODO</td><td>TODO</td>
    <td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td>
    <td>CAE</td>
    <td>TODO</td>
    <td>TODO</td><td>TODO</td>
    <td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td>
    <td>TODO</td>
    <td>TODO</td>
    <td>TODO</td>
    <td>TODO</td><td>TODO</td>
  </tr>
  <tr>
    <th>制动器线圈</th>
    <td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td>
    <td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td>
    <td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td>
    <td>TODO</td>
    <td>TODO</td>
    <td>TODO</td><td>TODO</td>
    <td>TODO</td><td>TODO</td><td>TODO</td><td>TODO</td>
    <td>TODO</td>
    <td>CAE</td>
    <td>TODO</td>
    <td>TODO</td><td>TODO</td>
  </tr>
</table>

---

## 快速开始

### 环境要求

- Python 3.9.13
- CUDA 11.x (推荐，用于 GPU 训练)
- MySQL 8.0
- MongoDB 6.0
- Redis 7.0

### 依赖安装

```bash
pip install torch==2.1.0+cu118 -f https://download.pytorch.org/whl/torch_stable.html
pip install pandas numpy matplotlib seaborn
pip install pymysql pymongo redis
pip install tsmoothie scipy openpyxl tqdm
```

### 数据库配置

编辑 `src/config.txt`，填入实际的数据库连接信息：

```
db_ip=<MySQL主机IP>
db_user=<MySQL用户名>
db_password=<MySQL密码>
db_database=<MySQL数据库名>
mongo_ip=<MongoDB主机IP>:<端口>
mongo_user=<MongoDB用户名>
mongo_password=<MongoDB密码>
redis_ip=<Redis主机IP>
redis_port=<Redis端口>
redis_db=0
redis_password=<Redis密码>
```

---

## 使用说明

### 1. 离线数据切分

将电梯原始 CSV 数据切分为轿厢行程与门动作周期，保存为 pickle 文件供训练使用。

```bash
cd src
python main_offlineSegment.py
```

在脚本中修改目标电梯参数与数据路径：

```python
paras = paras_QEBL8  # 选择目标电梯
directoryPath = "/path/to/csv/data/"  # CSV 数据目录
```

### 2. 模型训练

以制动器 CAE 模型为例：

```bash
cd src/Brake_CAE/代码
python train.py
```

在 `define.py` 中配置超参数：

```python
bld = 'QMH'          # 建筑代号
lift = 'L3'          # 电梯编号
cpnt = 'Brake'       # 部件类型
epoch = 200          # 训练轮次
lr = 0.001           # 学习率
batch_size = 512     # 批量大小
iptSz = 80           # 输入序列长度
threshold_max = 10   # 最大异常阈值
```

### 3. 异常检测评估

```bash
cd src/Brake_CAE/代码
python "eval&draw.py"      # 评估 + 可视化
python "eval&matrix.py"    # 混淆矩阵评估
```

评估输出：
- **异常样本 Excel 报告**：`异常样本_{建筑}_{电梯}.xlsx`
- **异常波形可视化**：包含扩展上下文的时序图
- **混淆矩阵**：Precision、Recall、F1 Score

### 4. 在线推理

```bash
cd src
python OnlineTest_Start.py
```

在脚本中选择目标电梯与时间点：

```python
dateStr = '2023-04-11 22:15:56'
paras = paras_QEBL8
```

---

## 传感器数据格式

系统采集的传感器数据包含以下通道：

| 通道名称 | 说明 | 单位 | 采样率 |
|:---|:---|:---|:---|
| Time | 时间戳 | — | 20 Hz |
| Motor | 牵引电机电流 | A | 20 Hz |
| Brake | 制动器线圈电流 | A | 20 Hz |
| Safety | 安全回路电流 | A | 20 Hz |
| Door | 门电机电流 | A | 20 Hz |
| Resv-1 | 预留通道 1 | — | 20 Hz |
| Resv-2 | 预留通道 2 | — | 20 Hz |
| Resv-3 | 预留通道 3 | — | 20 Hz |
| Distance | 轿厢位移 | m | 20 Hz |
| Velocity | 轿厢速度（计算值） | m/s | — |
| FFT-* | FFT 频域特征（计算值） | — | — |

---

## 许可证

本项目采用 [CC0 1.0 Universal](LICENSE) 许可证。

---

## 致谢

本项目在香港机电工程署（EMSD）的支持下完成，数据来源为香港多栋公共建筑的电梯远程监控系统。感谢所有参与数据采集、标注与系统开发的团队成员。
