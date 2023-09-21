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


warnings.filterwarnings('ignore')
# 设置打印选项，显示整数而不是科学计数法
pd.set_option('display.float_format', '{:.0f}'.format)


normal_path = r'E:\QMH\L3\pro_Door\数据\normal'
index_path = r'E:\QMH\L3\pro_Door\数据\index'
pickle_path = r'E:\QMH\L3\pro_Door\数据\pickle'
watch_path = r'E:\QMH\L3\pro_Door_v4\图片\观测'
model_path = r'E:\QMH\L3\pro_Door_v4\模型'


batch_size = 512
# Define the loss functions
criterion = nn.MSELoss(reduction='sum').cuda()
months = ['202209', '202210', '202211', '202212', '202301', '202302', '202303']
abnormal_threshold = 4.75
# Set hyperparameters
kernel_size = 7
stride = 2
input_size = 400
epoch = 500
lr = 0.001
