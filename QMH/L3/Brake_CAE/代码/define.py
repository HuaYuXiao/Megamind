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


bld = 'QMH'
lift = 'L3'
pklTp = 'Car'
cpnt = 'Brake'
mdTp = 'CAE'
months = ['202301', '202302', '202303','202304','202305']
months = ['202304','202305']

signal_path = fr'E:\{bld}\{lift}\{cpnt}_LAE\data\normal'
index_path = fr'E:\{bld}\{lift}\{cpnt}_LAE\data\index'
model_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}\模型'
scatter_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}\结果\散点'
KDE_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}\结果\KDE'
result_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}\结果'
watch_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}\观测'
code_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}\代码'

result_name = f"异常样本_{bld}_{lift}.xlsx"
mdNm = f'{bld}_{lift}_{cpnt}'
sgnNm = f'normal_{bld}_{lift}_{pklTp}'

# Define the loss functions
criterion = nn.MSELoss(reduction='sum').cuda()
epoch = 500
lr = 0.001
iptSz = 80
# Set hyperparameters
channel_big = 512
channel_small = 256
kernel_size = 12
stride = 6
padding = 2

batch_size = 512
threshold_max = 10
magnification = 0.1
abnormal_threshold = 5
