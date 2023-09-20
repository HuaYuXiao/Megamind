import os
import pandas as pd
import numpy as np
import warnings
import torch
import torch.nn as nn
from torch.utils import data
import matplotlib.pyplot as plt
from tqdm import trange
from tqdm import tqdm
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
from scipy.stats import skew,kurtosis
from sklearn.preprocessing import MinMaxScaler
import torch.nn.functional as F


warnings.filterwarnings('ignore')
# 设置打印选项，显示整数而不是科学计数法
pd.set_option('display.float_format', '{:.0f}'.format)


normal_path = r'E:\QMH\L3\pro_Door\数据\normal'
index_path = r'E:\QMH\L3\pro_Door\数据\index'
omit_path = r'E:\QMH\L3\pro_Door\图片\漏报'
pickle_path = r'E:\QMH\L3\pro_Door\数据\pickle'
model_path = r'E:\QMH\L3\pro_Door_v2\模型'
feature_path = r'E:\QMH\L3\pro_Door_v2\数据'


# Define the loss functions
criterion = nn.MSELoss()
months = ['202209', '202210', '202211', '202212', '202301', '202302', '202303']
months = ['202304', '202305', '202306']
# abnormal_threshold = 4.75
# Set the 模型 hyperparameters
encoding_dim = 64
batch_size = 32
epochs = 50
learning_rate = 0.001