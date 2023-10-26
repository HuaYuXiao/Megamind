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


bld = 'WCH'
lift = 'L9'
pklTp = 'Car'
cpnt = 'Motor'
mdTp = 'VAE'
months = ['202301', '202302', '202303','202304', '202305', '202306']

signal_path = fr'E:\{bld}\{lift}\{cpnt}_v1\数据\信号'
index_path = fr'E:\{bld}\{lift}\{cpnt}_v1\数据\序号'
model_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}\模型'
scatter_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}\结果\散点'
KDE_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}\结果\KDE'
result_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}\结果'
watch_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}\观测'
code_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}\代码'

result_name = f"异常样本_{bld}_{lift}.xlsx"
sgnNm = f'信号_{bld}_{lift}_{cpnt}'

# Define the loss functions
def vae_loss(recon_x, x, mu, logvar):
    # Reconstruction loss
    recon_loss = F.binary_cross_entropy(recon_x, x, reduction='sum')
    # KL divergence loss
    kl_loss = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
    return recon_loss + kl_loss  

def chdir(path):
    if not os.path.exists(path):
        os.makedirs(path)
    os.chdir(path)

epoch = 100
lr = 0.001
input_dim = 100
# Set hyperparameters
channel_big = 256
channel_small = 128
latent_dim = 20

batch_size = 512
threshold_max = 10
magnification = 0.05
abnormal_threshold = 3.5
