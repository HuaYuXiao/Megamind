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
import matplotlib.dates as mdates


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

rootPath = fr'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\TPG\L1'
prjPath = fr'{rootPath}\Door_CAE'
signal_path = fr'{prjPath}\数据\信号'
index_path = fr'{prjPath}\数据\序号'
model_path = fr'{prjPath}\模型'
resultPath = fr'{prjPath}\结果'
scatter_path = fr'{resultPath}\散点'
KDE_path = fr'{resultPath}\KDE'
watch_path = fr'{prjPath}\观测'
code_path = fr'{prjPath}\代码'
result_name = f"异常样本_{bld}_{lift}.xlsx"

# Define the loss functions
criterion = nn.L1Loss(reduction='mean').cuda()
epoch = 100
lr = 0.001
input_size = 160
# Set hyperparameters
channel_big = 512
channel_small = 256
channel_tiny = 128
kernel_size = 8
stride = 3
padding = 3

batch_size = 512
magnification = 1
abnormal_threshold = 4

color_left = 'tab:blue'
color_right = 'tab:red'
