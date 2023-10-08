import pandas as pd
import glob
import pickle
import warnings
import os
from tqdm import tqdm
import matplotlib as mpl
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
from tqdm import trange
from torch.utils import data
import torch
import torch.nn as nn
import torch.optim as optim
import openpyxl


warnings.filterwarnings('ignore')
mpl.rcParams['agg.path.chunksize'] = 10000


floor = 'L1'
months = ['202301', '202302', '202303', '202304', '202305', '202306']

pickle_path = r'E:\WCH\L1\Door_v1\数据\pickle'
watch_path = r'E:\WCH\L1\Door_v1\观察'
normal_path = r'E:\WCH\L1\Door_v1\数据\normal'
index_path = r'E:\WCH\L1\Door_v1\数据\index'
model_path = r'E:\WCH\L1\Door_v1\模型'
result_path = r'E:\WCH\L1\Door_v1\结果'
result_name = "result_L1.xlsx"

threshold_max = 0.1
magnification = 250
abnormal_threshold = 4

input_size = 200
lstm_big_size = 100
lstm_small_size = 50
fc_size = 25
batch_size = 1024
epoch = 100
lr = 0.001
criterion = nn.MSELoss().cuda()
