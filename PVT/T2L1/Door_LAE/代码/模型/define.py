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


rootPath = fr'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\PVT\T2L1'
watch_path = r'E:\PV\T2L1\pro_Door\观察'
normal_path = fr'{rootPath}\Door_LAE\数据\normal'
index_path = fr'{rootPath}\Door_LAE\数据\index'
model_path = fr'{rootPath}\Door_LAE\模型'


threshold_max = 0.4
input_size = 200
lstm_big_size = 100
lstm_small_size = 50
fc_size = 25
batch_size = 1024
epoch = 100
lr = 0.001
criterion = nn.MSELoss().cuda()
abnormal_threshold = 5
floor = 'T2L1'
months = ['202301', '202302', '202303', '202304', '202305', '202306', '202307', '202308']
