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
from torch.utils.data import TensorDataset
import torch.nn.functional as F


warnings.filterwarnings('ignore')
mpl.rcParams['agg.path.chunksize'] = 10000


building = 'WCH'
lift = 'L1'
months = ['202301', '202302', '202303', '202304', '202305', '202306']

rootPath = fr'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\{building}\{lift}'
projectPath = fr'{rootPath}\Door_LAE'
watch_path = fr'{projectPath}\观察'
signal_path = fr'{projectPath}\数据\信号'
index_path = fr'{projectPath}\数据\序号'
model_path = fr'{projectPath}\模型\v1'
result_path = fr'{projectPath}\结果'
result_name = f"异常样本_{lift}.xlsx"

threshold_max = 0.1
magnification = 250
abnormal_threshold = 4

input_size = 80
lstm_big_size = 40
lstm_small_size = 20
fc_size = 10
batch_size = 1024
epoch = 100
lr = 0.001
criterion = nn.MSELoss().cuda()
