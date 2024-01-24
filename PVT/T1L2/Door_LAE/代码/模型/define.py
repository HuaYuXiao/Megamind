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


warnings.filterwarnings('ignore')
mpl.rcParams['agg.path.chunksize'] = 10000


pickle_path = r'E:\PV\T1L2\pro_Door\数据\pickle'
watch_path = r'E:\PV\T1L2\pro_Door\观察'
normal_path = r'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\PVT\T1L2\Door_LAE\数据\normal'
index_path = r'E:\PV\T1L2\pro_Door\数据\index'
model_path = r'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\PVT\T1L2\Door_LAE\模型'


threshold_max = 0.15
input_size = 32
lstm_big_size = 16
lstm_small_size = 8
fc_size = 4
batch_size = 1024
epoch = 100
lr = 0.001
criterion = nn.MSELoss().cuda()
abnormal_threshold = 5
floor = 'T1L2'
months = ['202301', '202302', '202303', '202304', '202305', '202306', '202307', '202308']
