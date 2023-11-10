
import os

# os.chdir('C:/Users/SJ CHAI/Dropbox/Spyder_Dropbox/Elevator EMSD code/runErgatianScript/hkdtscripts')
os.chdir('C:/Users/chais/Dropbox/Spyder_Dropbox/Elevator EMSD code/runErgatianScript/hkdtscripts')
# os.chdir('C:/Users/sjcha/Dropbox/Spyder_Dropbox/Elevator EMSD code/runErgatianScript/hkdtscripts')

import MySqlUtil
import MongoUtil
import RedisUtil

from datetime import datetime,timedelta
import sys
import json
import pandas as pd
import importlib
import numpy as np
import time
import torch
from torch import nn
import threading

import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
# from utils_lift import *
# from utils_lift_VTCL4 import *

from utils_mySQL import *

from paras_lift import paras_EMSDHQL11 # 选择电梯参数
# from utils_lift_QEBL8 import *


# os.chdir("C:/Users/chais/Dropbox/Spyder_Dropbox/Elevator EMSD code/Utils/")
# from utils_ErgatianLifts import * 


#%% 选择电梯并计算 - 实时脚本

# dateStr = '2022-11-05 10:50:19'
# dateStr = '2023-02-25 06:35:03'
dateStr = '2023-10-21 19:00:39' # 定义获取数据的时间

# dateStr = '2022-08-31 01:12:00' # 选择日期
# dateStr = '2022-09-04 09:12:33'
# dateStr = '2022-09-13 18:36:33'

paras = paras_EMSDHQL11 # 选择电梯参数

Lift_ID = paras['Lift_ID']

df, data = Load_Build_DataFrame(dateStr, paras, Lift_ID) # 从mySQL获取dateStr之前1分钟的数据
# module = importlib.import_module('devpy' + data[4])
# operation_class = getattr(module, "runMethod")
# result,CarSeg_Stats,DoorSeg_Stats = operation_class(df)
# print(result)    

#%% 选择电梯并计算 - hourly脚本

# dateStr = '2022-11-05 10:50:19'
# dateStr = '2023-02-25 06:35:03'
# dateStr = '2023-10-20 11:00:39'

# # dateStr = '2022-08-31 01:12:00' # 选择日期
# # dateStr = '2022-09-04 09:12:33'
# # dateStr = '2022-09-13 18:36:33'

# paras = paras_EMSDHQL11

# Lift_ID = paras['Lift_ID']

# df, data = Load_Build_DataFrameHourly(dateStr, paras, Lift_ID)
# module = importlib.import_module('devpy' + data[4])
# operation_class = getattr(module, "runMethod_hourly")
# result,CarSeg_Stats,DoorSeg_Stats = operation_class(df)
# print(result)    
#%% XXX

df['Time'] = pd.to_datetime(df['Time'],errors='coerce', format='%Y-%m-%d %H:%M:%S:%f')
df = df.set_index('Time') 

df['Velocity'] = np.abs(df['Distance'].diff(periods=20))  # calculate the abs velocity
df = df.interpolate().fillna(method='bfill') # 用插值法补全缺失数据 
