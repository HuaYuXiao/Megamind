# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Unsupervised fault detection system for elevators using autoencoders, developed for Hong Kong's Electrical and Mechanical Services Department (EMSD). The system monitors three elevator components — Door Motor, Traction Motor, and Brake Coil — using 1D Convolutional AutoEncoder (CAE) architecture. Anomalies are detected via reconstruction error exceeding learned thresholds.

## Tech Stack

- Python 3.9.13, PyTorch 2.1.0 (CUDA GPU), Windows 10
- No package manager, build system, tests, CI/CD, or linter configs exist
- Key dependencies: `torch`, `pandas`, `numpy`, `matplotlib`, `seaborn`, `pymongo`, `redis`, `tsmoothie`, `scipy`, `openpyxl`

## Architecture

Two main pipelines, both in `src/`:

**Online pipeline** (real-time monitoring):
- Entry: `OnlineTest_Start.py` — loads sensor data from MongoDB/Redis, segments into cycles, applies Kalman filtering, runs anomaly detection with trained models
- Utilities: `utils_OnlineTest.py` (data loading, distance/velocity filtering)
- DB config: `config.txt` (credentials), `ConstantUtil.py` (config loader), `MongoUtil.py`, `RedisUtil.py`

**Offline pipeline** (batch processing for training data prep):
- Entry: `main_offlineSegment.py` — reads CSV files, segments elevator rides into car-motion and door-motion cycles, saves as pickle
- Utilities: `utils_offlineSegment.py` (segmentation + Kalman smoothing), `utils_ErgatianLifts.py`

**Component modules** — each in its own directory under `src/`:

| Directory | Architecture |
|-----------|-------------|
| `Door_CAE/` | Conv1D AutoEncoder for door motor |
| `Motor_CAE/` | Conv1D AutoEncoder for traction motor |
| `Brake_CAE/` | Conv1D AutoEncoder for brake coil |

Each module contains: `model.py` (PyTorch model), `train.py` (training loop with Adam + MSE loss), `define.py` (hyperparameters/paths), `eval*.py` (evaluation + anomaly flagging), and visualization scripts (`drawModel.py`/`plot.py`). Model checkpoints are `.pt` files with version suffixes.

`Door_CAE/` also has Jupyter notebooks for interactive data exploration: `split.ipynb` (data segmentation), `makeData.ipynb` (data preparation), `eval&draw.ipynb` (evaluation + visualization), `drawModel.ipynb` (model architecture visualization), `unzip.ipynb`.

## CAE Architecture Document

`CAE.md` in the project root contains detailed architecture documentation for the 1D Convolutional AutoEncoder, including layer-by-layer tensor dimension derivations, hyperparameter tables for all three CAE variants (Brake/Door/Motor), and the anomaly scoring mechanism.

## Database Architecture

**MongoDB** (`db_xgdt` database):
- `elevators` collection: device metadata, keyed by `lift_id` (e.g., `QEBL8`)
- `sensor_points` collection: measurement point configs with `elevator_id`, `device_type`, `measurement_type_id`
- `sensor_data` collection: timeseries data with `meta.point_id` and `ts` fields, stores 180 billion records

**Redis** (db 1):
- Hash keys store elevator runtime status: `result_id`, `lift_id`, `floor_id`, `last_status`, `period_start`, `period_end`, `post_time`, `is_reset`
- Used for low-latency queries from frontend and alert services

**Connection setup**: `MongoUtil.py` and `RedisUtil.py` are singleton modules. `ConstantUtil.py` loads credentials from `config.txt`. MongoDB authenticates via `admin` database; Redis uses connection pool.

## Elevator Parameters

`paras_lift.py` defines per-elevator configuration dicts (25+ elevators across 10+ buildings: EMSD, WCH, PV, WPS, OBS, VTC, FSD, TPG, QMH, QEH, HWE). Each dict contains sensor ranges, floor positions, door waveform types, and anomaly thresholds. The naming convention is `paras_{Building}{LiftID}` (e.g., `paras_EMSDHQL08`, `paras_FSDL1`).

## Sensor Data

Columns: Time, Motor, Brake, Safety, Door, Resv-1, Resv-2, Resv-3, Distance (plus computed Velocity, FFT features). Data comes from RMU (Remote Monitoring Units) installed on elevators at 20Hz sampling rate.

## Running Scripts

Scripts are run directly as standalone Python files. No orchestration framework. Each component's `train.py` and `eval*.py` have hardcoded file paths (typically `E:\` drive) that must be adjusted per environment.

## Language Notes

- Most variable names, comments, and docstrings are in Chinese
- Directory names mix Chinese (`代码`, `模型`, `切分`) and English (`code`, `scripts`, `net`)
- The README progress table tracks which building/lift/component combinations have been completed (CAE/VAE/TODO)
