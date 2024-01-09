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
from datetime import datetime
import logging
import glob
from matplotlib import dates as mdates
import zipfile
import tarfile
# import yaml


warnings.filterwarnings("ignore")


building = 'WCH'
lift = 'L2'

cpnt = 'Door'
modelType = 'CAE'

pklName = f'{building}_{lift}_Door' if cpnt == 'Door' else f'{building}_{lift}_Car'
modelName = f'{building}_{lift}_{cpnt}'
rootPath = fr'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\{building}\{lift}'
prjPath = fr'{rootPath}\{cpnt}_{modelType}'

monthsTrain = ['202304', '202305', '202306']
monthsTest = ['202301', '202302', '202303']
months = monthsTrain + monthsTest


dataPath = fr'{prjPath}\数据'
signalPath = fr'{dataPath}\信号'
indexPath = fr'{dataPath}\序号'
modelPath = fr'{prjPath}\模型'
resultPath = fr'{prjPath}\结果'
scatterPath = fr'{resultPath}\散点图'
KDEPath = fr'{resultPath}\KDE图'
watchPath = fr'{prjPath}\观测'
codePath = fr'{prjPath}\代码'
resultName = f"异常样本_{modelName}.xlsx"

inputSize = 120
validLen = 80

# Set hyperparameters
kernelSize = 8
stride = 3
padding = 3

batchSize = 512
channelBig = 512
channelMid = 256
channelTiny = 128

epoch = 100
lr = 0.001
magnification = 10
thresAbnormal = 3.25

colorLeft = 'tab:blue'
colorRight = 'tab:red'


# Save the list，如果输出文件夹不存在，则创建它
def chdir(path):
    if not os.path.exists(path):
        os.makedirs(path)
    os.chdir(path)
