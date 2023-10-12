
import os
import pandas as pd
import numpy as np
from datetime import datetime
from datetime import timedelta
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
import glob
from tsmoothie.smoother import *
import time
import sys
import warnings
warnings.filterwarnings('ignore')

os.chdir("/home/gyj/Desktop/qiefen/")
from paras_lift import paras_QEBL8
from utils_offlineSegment import Data_offlinesegment


# directoryPath = "E:/Lift Dataset/11_Hing Wah Estate/L1/202301/"
directoryPath = "/home/gyj/Desktop/qiefen/QEL8_202211/"  # 电梯csv数据储存位置

# %%
###########################################################################
########################## Segment dataset ##############################
###########################################################################

paras = paras_QEBL8
symbol = 1
CarSeg_list1 = []
DoorSeg_list1 = []
k = 0

for file_name in glob.glob(directoryPath + '*.csv'):
    k = k + 1
    print(str(k) + '/31')
    print(file_name)
    dataset = pd.read_csv(file_name, engine='python', index_col = False)
    # dataset = dataset.dropna(how='all')
    # 对于大部分电梯symbol = 0；对于医院2部电梯 symbol = 1
    CarSeg_list, DoorSeg_list = Data_offlinesegment(dataset, paras, symbol)
    print(len(CarSeg_list))
    print(len(DoorSeg_list))
    CarSeg_list1 = CarSeg_list1 + CarSeg_list
    DoorSeg_list1 = DoorSeg_list1 + DoorSeg_list
    print(len(CarSeg_list1))
    print(len(DoorSeg_list1))

# #%% 
# ###########################################################################
# ############################### 画图 ###################################
# ###########################################################################

# # df = df.set_index('Time') # set datetime-based index
# # df.index = pd.to_datetime(df.index)
# # df = df.rename(columns={'Time': 'index'})

# sequence = DoorSeg_list[22]


# sequence['Time']=pd.to_datetime(sequence['Time']) # convert to datetime
# sequence = sequence.set_index('Time') # set datetime-based index
# EgPlot(x1, paras['Lift_Name'], 12, 5, 1.5, 2)   

# %%
###################################################
################ Save the list ####################
###################################################

import pickle

with open('/home/gyj/Desktop/qiefen/QEL8_202211/KF_QE_CarSegList_202211', 'wb') as f:
    pickle.dump(CarSeg_list1, f)

with open('/home/gyj/Desktop/qiefen/QEL8_202211/KF_QE_DoorSegList_202211', 'wb') as f:
    pickle.dump(DoorSeg_list1, f)
