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
from scipy.stats import gaussian_kde


warnings.filterwarnings('ignore')
mpl.rcParams['agg.path.chunksize'] = 10000


building = 'PVT'
lift = 'T1L1'
months = ['202301', '202302', '202303', '202304', '202305', '202306', '202307', '202308']

rootPath = fr'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\PVT\T1L1'
pickle_path = fr'E:\PV\{lift}\pro_Door\数据\pickle'
watch_path = fr'E:\PV\{lift}\pro_Door\观察'
normal_path = fr'{rootPath}\Door_CAE\数据\normal'
index_path = fr'{rootPath}\Door_CAE\数据\index'
model_path = fr'{rootPath}\Door_CAE\模型'
scatter_path = fr'{rootPath}\pro_Door\result\scatter'
KDE_path = fr'{rootPath}\result\KDE'

threshold_max = 0.2
input_size = 25
lstm_size = 15
fc_size = 5
batch_size = 1024
epoch = 100
lr = 0.001
criterion = nn.MSELoss().cuda()
abnormal_threshold = 7

