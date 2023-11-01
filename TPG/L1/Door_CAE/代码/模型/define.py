import os
import pandas as pd
import numpy as np
import warnings
import torch
import torch.nn as nn
from torch.utils import data
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import trange
from tqdm import tqdm
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import torch.nn.functional as F
from scipy.stats import gaussian_kde
import openpyxl
import pickle
import shutil
import datetime

warnings.filterwarnings('ignore')
# 设置打印选项，显示整数而不是科学计数法
pd.set_option('display.float_format', '{:.0f}'.format)
# 设置全局字体大小
plt.rcParams['font.size'] = 12


bld = 'TPG'
lift = 'L1'
cpnt = 'Door'
mdNm = f'{bld}_{lift}_{cpnt}'
months = ['202301', '202302', '202303','202304', '202305', '202306','202307', '202308', '202309']

signal_path = fr'E:\{bld}\{lift}\Door_CAE\数据\信号'
index_path = fr'E:\{bld}\{lift}\Door_CAE\数据\序号'
model_path = fr'E:\{bld}\{lift}\Door_CAE\模型'
scatter_path = fr'E:\{bld}\{lift}\Door_CAE\结果\散点'
KDE_path = fr'E:\{bld}\{lift}\Door_CAE\结果\KDE'
result_path = fr'E:\{bld}\{lift}\Door_CAE\结果'
watch_path = fr'E:\{bld}\{lift}\Door_CAE\观测'
code_path = fr'E:\{bld}\{lift}\Door_CAE\代码'
result_name = f"异常样本_{bld}_{lift}.xlsx"

# Define the loss functions
criterion = nn.MSELoss(reduction='sum').cuda()
epoch = 100
lr = 0.001
input_size = 160
# Set hyperparameters
channel_big = 512
channel_small = 256
channel_tiny = 128
kernel_size = 6
stride = 2
padding = 2

batch_size = 512
threshold_max = 0.2
magnification = 1
abnormal_threshold = 4

color_left = 'tab:blue'
color_right = 'tab:red'
