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
import concurrent.futures


warnings.filterwarnings("ignore")


building = 'EMSD'
lift = 'L11'

cpnt = 'Door'
modelType = 'CAE'

monthsTrain = ['202302', '202303','202311']
monthsTest = ['202301','202304','202305','202309']
months = monthsTest + monthsTrain

pklName = f'{building}_{lift}_Door' if cpnt == 'Door' else f'{building}_{lift}_Car'
modelName = f'{building}_{lift}_{cpnt}'
rootPath = fr'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\{building}\{lift}'
prjPath = fr'{rootPath}\{cpnt}_{modelType}'
dataPath = fr'{prjPath}\data'
signalPath = fr'{dataPath}\signal'
indexPath = fr'{dataPath}\index'
modelPath = fr'{prjPath}\model'
resultPath = fr'{prjPath}\result'
scatterPath = fr'{resultPath}\scatter'
KDEPath = fr'{resultPath}\KDE'
watchPath = fr'{prjPath}\watch'
codePath = fr'{prjPath}\scripts'
resultName = f"异常样本_{modelName}.xlsx"

inputSize = 90
validLen = 60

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
# 定义 Smooth L1 损失函数
criterion = nn.SmoothL1Loss(reduction='mean')

magnification = 20
thresAbnormal = 2.75

colorLeft = 'tab:blue'
colorRight = 'tab:red'


# Save the list，如果输出文件夹不存在，则创建它
def chdir(path):
    if not os.path.exists(path):
        os.makedirs(path)
    os.chdir(path)


def plot(sequence, cpnt, month, segID, each_score=0):
    fig, ax1 = plt.subplots(figsize=(25.6, 9.6))

    lns1 = ax1.plot(sequence['Door'],
                    color='#1F77B4',
                    label='Door Motor', 
                    linewidth=4 if cpnt == 'Door' else 2)
    lns2 = ax1.plot(sequence['Brake'],
                    color='#2C9F2C',
                    label='Brake Coil', 
                    linewidth=4 if cpnt == 'Brake' else 2)

    ax1.tick_params(axis='y', labelcolor=colorLeft)
    ax1.set_ylim([0, 1.5])
    ax1.set_ylabel('Door Motor / Brake Coil Current (A)', color=colorLeft)

    # instantiate a second axes that shares the same x-axis
    ax2 = ax1.twinx()
    lns4 = ax2.plot(sequence['Motor'],
                    color=colorRight,
                    label='Traction Motor',
                    linewidth=4 if cpnt == 'Motor' else 2)
    ax2.grid(False)
    # we already handled the x-label with ax1
    ax2.set_ylabel('Traction Motor Current (A)', color=colorRight)  
    ax2.tick_params(axis='y', labelcolor=colorRight)
    ax2.set_ylim([0, 40])
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))

    # otherwise the right y-label is slightly clipped       
    fig.tight_layout()  
    # set all labels in one legend
    lns = lns1 + lns2 + lns4
    labs = [l.get_label() for l in lns]

    ax1.legend(lns, labs, loc='upper right')

    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    plt.title(f'{modelName} {month} #{segID} {duration}s {each_score}')

    plt.savefig(f'{building}_{lift}_{cpnt}_{month} #{segID}.jpg')
    plt.close('all')
