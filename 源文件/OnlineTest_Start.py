# -*- coding: utf-8 -*-
"""
Created on Wed Jul 20 01:33:39 2022

@author: chais
"""

import os

os.chdir('C:/Users/SJ CHAI/Dropbox/Spyder_Dropbox/Elevator EMSD code/runErgatianScript/hkdtscripts')
# os.chdir('C:/Users/chais/Dropbox/Spyder_Dropbox/Elevator EMSD code/runErgatianScript/hkdtscripts')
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
from utils_lift import *

from utils_OnlineTest import *

from paras_lift import paras_QEBL8
# from utils_lift_QEBL8 import *


# os.chdir("C:/Users/chais/Dropbox/Spyder_Dropbox/Elevator EMSD code/Utils/")
# from utils_ErgatianLifts import * 


#%% 选择电梯并计算

# dateStr = '2022-11-05 10:50:19'
# dateStr = '2023-02-25 06:35:03'
dateStr = '2023-04-11 22:15:56'

# dateStr = '2022-08-31 01:12:00' # 选择日期
# dateStr = '2022-09-04 09:12:33'
# dateStr = '2022-09-13 18:36:33'

paras = paras_QEBL8

Lift_ID = paras['Lift_ID']

df, data = Load_Build_DataFrame(dateStr, paras, Lift_ID) #从数据库直接读取数据



module = importlib.import_module('devpy' + data[4])
operation_class = getattr(module, "runMethod")
result,CarSeg_Stats,DoorSeg_Stats = operation_class(df)
print(result)    

df['Time'] = pd.to_datetime(df['Time'],errors='coerce', format='%Y-%m-%d %H:%M:%S:%f')
df = df.set_index('Time') 

df['Velocity'] = np.abs(df['Distance'].diff(periods=20))  # calculate the abs velocity
df = df.interpolate().fillna(method='bfill') # 用插值法补全缺失数据 
#%% segment and data preprocessing

# df['Time'] = pd.to_datetime(df['Time'],errors='coerce', format='%Y-%m-%d %H:%M:%S:%f')
# df = df.set_index('Time')
# dataset_raw = dataset_raw[['Motor','Brake','Safety','Door','Resv-1','Resv-2','Resv-3','Distance']]
df = df[['Motor','Brake','Safety','Door','Resv-1','Resv-2','Resv-3','Distance']]

# df.loc[df['Brake'] < 0.2,'Brake'] = 0
CarSeg_list, DoorSeg_list = Data_segment(df, paras, 0.3, 1)

# CarSeg_list, DoorSeg_list = Data_segment(df, paras, 0.5, 2)
# CarSeg_list, DoorSeg_list = Data_segment(df, paras, 0.5, 3)

# CarSeg_list, DoorSeg_list = Data_segment(df)
# CarSeg_list, DoorSeg_list = Data_segmentV2(df,paras)



# CarStat_list, DoorStat_list, event_list3 = do_action_QEBL8(df,paras, CarSeg_list,DoorSeg_list)
CarStat_list, DoorStat_list, event_list3 = do_action(df,paras, CarSeg_list,DoorSeg_list)




#%% 画图(segment)


# df = df.set_index('Time') # set datetime-based index
# df.index = pd.to_datetime(df.index)
# df = df.rename(columns={'Time': 'index'})

sequence =  DoorSeg_list[0]

# sequence = df.copy()
sequence['Time']=pd.to_datetime(sequence['Time']) # convert to datetime
sequence = sequence.set_index('Time') # set datetime-based index
EgPlot_KF(sequence, paras['Lift_Name'], 12, 5, 1.5, 2)   

EgPlot_RawVSKF(sequence['Motor'],sequence['Motor_KF'], paras['Lift_Name'], 12, 5, 1.5, 2)
#%% 滤波处理和画图(sequence)

# df['Velocity'] = np.abs(df['Distance'].diff())*20  # calculate the abs velocity


df = DistVel_FilterA(df,2,0.05) # 滤波速度和距离 - Method A
df = DistVel_FilterB(df,0.5,3.3) # 滤波速度和距离 - Method B


EgPlot_Comparison(df, paras['Lift_Name'], 12, 28, 1.5, 2)   # raw distance  Dist A 和 Dist B对比  

EgPlot_Distance(df, paras['Lift_Name'], 12, 22, 1.5, 2) # raw distance 和 Dist A d对比  
