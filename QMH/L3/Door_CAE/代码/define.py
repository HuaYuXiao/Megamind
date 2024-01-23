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


warnings.filterwarnings('ignore')
# 设置打印选项，显示整数而不是科学计数法
pd.set_option('display.float_format', '{:.0f}'.format)
# 设置全局字体大小
plt.rcParams['font.size'] = 12


building = 'QMH'
lift = 'L3'
cpnt = 'Door'
modelType = 'CAE'

months = ['202209', '202210', '202211', '202212', '202301', '202302', '202303']


normal_path = fr'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\QMH\L3\Door_LAE\数据\normal'
index_path = fr'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\QMH\L3\Door_LAE\数据\index'
pickle_path = fr'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\QMH\L3\Door_LAE\数据\pickle'
model_path = fr'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\QMH\L3\Door_CAE\模型'
scatter_path = fr'E:\QMH\{lift}\pro_Door_v4\结果\散点'
KDE_path = fr'E:\QMH\{lift}\pro_Door_v4\结果\KDE'
result_path = fr'E:\QMH\{lift}\pro_Door_v4\结果'
result_name = f"异常样本_{lift}.xlsx"

batch_size = 512
# Define the loss functions
criterion = nn.MSELoss(reduction='mean').cuda()
input_size = 400
# Set hyperparameters
channel_big = 256
channel_small = 128
kernel_size = 30
stride = 12
epoch = 200
lr = 0.001

magnification = 0.1
abnormal_threshold = 3.25
