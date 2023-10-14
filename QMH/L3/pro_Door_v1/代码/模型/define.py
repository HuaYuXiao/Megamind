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
from scipy.stats import gaussian_kde


warnings.filterwarnings('ignore')
# 设置打印选项，显示整数而不是科学计数法
pd.set_option('display.float_format', '{:.0f}'.format)


lift = 'L3'
months = ['202209', '202210', '202211', '202212', '202301', '202302', '202303']

normal_path = r'E:\QMH\L3\pro_Door\数据\normal'
index_path = r'E:\QMH\L3\pro_Door\数据\index'
omit_path = r'E:\QMH\L3\pro_Door\图片\漏报'
pickle_path = r'E:\QMH\L3\pro_Door\数据\pickle'
watch_path = r'E:\QMH\L3\pro_door\图片\观测'
scatter_path = r'E:\QMH\L3\pro_Door\result\scatter'
KDE_path = r'E:\QMH\L3\pro_Door\result\KDE'

batch_size = 1024
# Define the loss functions
criterion = nn.MSELoss(reduction='sum').cuda()
abnormal_threshold = 4.75
# Set the 模型 hyperparameters
input_size = 400
lstm_size = 200
fc_size = 100
epoch = 100
lr = 0.001
# 判断是否为空的阈值
threshold_max = 0.8
window_size = 120
