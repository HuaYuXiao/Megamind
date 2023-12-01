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
import logging
import glob
from matplotlib import dates as mdates
import zipfile
import tarfile


building = 'VTC'
lift = 'L5'

cpnt = 'Door'
modelType = 'CAE'

modelName = f'{building}_{lift}_{cpnt}'
rootPath = fr'E:\{building}\{lift}'
prjPath = fr'E:\{rootPath}\{cpnt}_{modelType}'

monthsTrain = ['202307', '202308', '202309']
monthsTest = ['202301', '202302', '202303','202304', '202305', '202306']
months = monthsTrain + monthsTest


signalPath = fr'{prjPath}\数据\信号'
indexPath = fr'{prjPath}\数据\序号'
modelPath = fr'{prjPath}\模型'
scatterPath = fr'{prjPath}\结果\散点'
KDEPath = fr'{prjPath}\结果\KDE'
resultPath = fr'{prjPath}\结果'
watchPath = fr'{prjPath}\观测'
codePath = fr'{prjPath}\代码'
resultName = f"异常样本_{building}_{lift}.xlsx"

inputSize = 160
# Set hyperparameters
kernelSize = 8
stride = 3
padding = 3

batchSize = 512
channelBig = 512
channelMid = 256
channelTiny = 128

# Define the loss functions
criterion = nn.MSELoss(reduction='mean').cuda()
epoch = 100
lr = 0.001
magnification = 1
thresAbnormal = 4

colorLeft = 'tab:blue'
colorRight = 'tab:red'

# Save the list，如果输出文件夹不存在，则创建它
def chdir(path):
    if not os.path.exists(path):
        os.makedirs(path)
    os.chdir(path)
