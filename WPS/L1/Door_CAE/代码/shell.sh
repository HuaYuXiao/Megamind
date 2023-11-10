#!/bin/bash


# 写入define.py文件
cat <<EOF >> test.py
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
import sys


warnings.filterwarnings('ignore')
# 设置打印选项，显示整数而不是科学计数法
pd.set_option('display.float_format', '{:.0f}'.format)
# 设置全局字体大小
plt.rcParams['font.size'] = 12


color_left = 'tab:blue'
color_right = 'tab:red'

EOF


# 提供给用户的选择范围
optBld=("EMSD" "WCH" "PV" "WPS" "OBS" "VTC" "FSD" "TPG" "QMH" "QEH" "HWE")
# 使用select语句提供一个菜单供用户选择
echo "请选择研究大楼: "
select bld in "${optBld[@]}"
do
    case $bld in
        "EMSD")
            optLift=("L5" "L6" "L8" 'L10' 'L11' 'L12')
            break
            ;;
        "WCH")
            optLift=("L1" "L2" "L8" 'L9' 'L13' 'L15')
            break
            ;;
        "PV")
            optLift=("T1L1" "T1L2" "T2L1" 'T2L2')
            break
            ;;
        "WPS")
            optLift=("L1")
            break
            ;;
        "OBS")
            optLift=("L16")
            break
            ;;
        "VTC")
            optLift=("L4" 'L5')
            break
            ;;
        "FSD")
            optLift=("L1" 'L2' 'L3' 'L4')
            break
            ;;
        "TPG")
            optLift=("L1")
            break
            ;;
        "QMH")
            optLift=('L3')
            break
            ;;
        "QEH")
            optLift=("L8")
            break
            ;;
        "HWE")
            optLift=("L1" 'L2')
            break
            ;;
        *)
            echo "无效选择，请重新选择."
            ;;
    esac
done

# 使用select语句提供一个菜单供用户选择电梯
echo "请选择研究电梯: "
select lift in "${optLift[@]}"
do
    if [ -n "$lift" ]; then
        break
    else
        echo "请重新选择"
    fi
done

# 通过read命令获取用户输入的研究信号
optCpnt=("Door" 'Motor' 'Brake')
# 使用select语句提供一个菜单供用户选择
echo "请选择研究信号: "
select cpnt in "${optCpnt[@]}"
do
    if [ -n "$cpnt" ]; then
        break
    else
        echo "请重新选择"
    fi
done

# 通过read命令获取用户输入的研究信号
optMdTp=("LAE" 'CAE' 'VAE')
# 使用select语句提供一个菜单供用户选择
echo "请选择模型结构: "
select mdTp in "${optMdTp[@]}"
do
    if [ -n "$mdTp" ]; then
        break
    else
        echo "请重新选择"
    fi
done

cat <<EOF >> test.py
bld = '$bld'
lift = '$lift'
cpnt = '$cpnt'
mdTp = '$mdTp'

months = ['202301', '202302', '202303','202304', '202305', '202306','202307', '202308', '202309']

flNm = f'{bld}_{lift}_{cpnt}'
flPth = r'E:\{bld}\{lift}\{cpnt}_{mdTp}'

signal_path = fr'\数据\信号'
index_path = fr'{flPth}\数据\序号'
model_path = fr'{flPth}\模型'
scatter_path = fr'{flPth}\结果\散点'
KDE_path = fr'{flPth}\结果\KDE'
result_path = fr'{flPth}\结果'
watch_path = fr'{flPth}\观测'
code_path = fr'{flPth}\代码'
result_name = f"异常样本_{bld}_{lift}.xlsx"

EOF


# 提示用户输入一个正整数
read -p "请输入批次大小: " batchSz
batchSz="${batchSz:-512}"
# 检查用户输入是否为正整数
if [[ $batchSz =~ ^[0-9]+$ ]] && [ $batchSz -gt 0 ]; then
    :
else
    echo "请重新输入"
fi

# 通过read命令获取用户输入的研究信号
optLsTp=(L1 MSE)
# 使用select语句提供一个菜单供用户选择
echo "请选择损失函数: "
select lsTp in "${optLsTp[@]}"
do
    if [ -n "$lsTp" ]; then
        break
    else
        echo "请重新选择"
    fi
done

# 提示用户输入一个正整数
read -p "请输入训练轮次: " epoch
epoch="${epoch:-100}"
# 检查用户输入是否为正整数
if [[ $epoch =~ ^[0-9]+$ ]] && [ $epoch -gt 0 ]; then
    :
else
    echo "请重新输入"
fi

# 提示用户输入一个浮点数
read -p "请输入学习率: " lr
lr="${lr:-0.001}"
# 检查用户输入是否为浮点数
if [[ $lr =~ ^[0-9]+(\.[0-9]+)?$ ]]; then
    :
else
    echo "请重新输入"
fi

# 提示用户输入一个正整数
read -p "请输入输入尺寸: " iptSz
iptSz="${iptSz:-120}"
# 检查用户输入是否为正整数
if [[ $iptSz =~ ^[0-9]+$ ]] && [ $iptSz -gt 0 ]; then
    :
else
    echo "请重新输入"
fi

cat <<EOF >> test.py
# Set hyperparameters
batch_size = $batchSz
# Define the loss functions
criterion = nn.${lsTp}Loss(reduction='mean').cuda()
epoch = $epoch
lr = $lr

input_size = $iptSz
EOF


# 根据mdTp的值进入不同分支
case $mdTp in
    "LAE")

        ;;
    "CAE")
        # 提示用户输入一个正整数
        read -p "请输入较大通道: " channel_big
        channel_big="${channel_big:-512}"
        # 检查用户输入是否为正整数
        if [[ $channel_big =~ ^[0-9]+$ ]] && [ $channel_big -gt 0 ]; then
            :
        else
            echo "请重新输入"
        fi

        read -p "请输入中间通道: " channel_small
        channel_small="${channel_small:-256}"  # 设置默认值为256
        # 检查用户输入是否为正整数
        if [[ $channel_small =~ ^[0-9]+$ ]] && [ $channel_small -gt 0 ]; then
            :
        else
            echo "请重新输入"
        fi

        read -p "请输入较小通道: " channel_tiny
        channel_tiny="${channel_tiny:-128}"  # 设置默认值为256
        # 检查用户输入是否为正整数
        if [[ $channel_tiny =~ ^[0-9]+$ ]] && [ $channel_tiny -gt 0 ]; then
            :
        else
            echo "请重新输入"
        fi

        read -p "请输入卷积核: " kernel_size
        kernel_size="${kernel_size:-8}"  # 设置默认值为256
        # 检查用户输入是否为正整数
        if [[ $kernel_size =~ ^[0-9]+$ ]] && [ $kernel_size -gt 0 ]; then
            :
        else
            echo "请重新输入"
        fi

        read -p "请输入步幅: " stride
        stride="${stride:-3}"  # 设置默认值为256
        # 检查用户输入是否为正整数
        if [[ $stride =~ ^[0-9]+$ ]] && [ $stride -gt 0 ]; then
            :
        else
            echo "请重新输入"
        fi

        read -p "请输入池化: " padding
        padding="${padding:-3}"  # 设置默认值为256
        # 检查用户输入是否为正整数
        if [[ $padding =~ ^[0-9]+$ ]] && [ $padding -gt 0 ]; then
            :
        else
            echo "请重新输入"
        fi

        cat << EOF >> test.py
channel_big = $channel_big
channel_small = $channel_small
channel_tiny = $channel_tiny
kernel_size = $kernel_size
stride = $stride
padding = $padding

EOF
        ;;
    "VAE")

        ;;
esac




