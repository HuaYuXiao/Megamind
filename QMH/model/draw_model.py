import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from scipy.stats import gaussian_kde
import warnings
import torch
import torch.nn as nn
from torch.utils import data
from tqdm import tqdm


def get_score(month):
    os.chdir(r'E:\QMH\L3\pro_door\data\normal')
    normal_name = f'normal_QMH_L3_Door_{month}.csv'
    normal = pd.read_csv(normal_name)

    os.chdir(r'E:\QMH\L3\pro_door\model\v12')
    ai_model = torch.load('model_QMH_L3_door_v12.pt')
    ai_model = ai_model.cuda()
    ai_model.eval()

    test_data = torch.FloatTensor(np.array(normal))
    test_iter = data.DataLoader(test_data, batch_size, shuffle=False, drop_last=True)

    whole_score = []
    k = 0
    for each_data in tqdm(test_iter):
        each_data = each_data.cuda()
        y_pred = ai_model(each_data)
        y_pred = y_pred.squeeze()

        for i in range(batch_size):
            k += 1
            s = criterion(each_data[i], y_pred[i]).cpu().detach().numpy()
            s = float(s)
            s = round(s, 3)

            if s < 20:
                whole_score.append(s)
            else: 
                continue

    return whole_score


def draw_scatter(y_data, month, scatter_path):
    if month == 'all':
        plt.figure(figsize=(24,8))

    # 使用数据点的索引作为 x 轴值
    x_data = range(len(y_data))

    # 绘制散点图
    plt.scatter(x_data, y_data, color='red', marker='o', s=2, alpha=0.5)

    plt.ylim(0, 15)
    plt.xlabel('Index')
    plt.ylabel('score')
    plt.title('Scatter Plot of '+month)
    
    os.chdir(scatter_path)
    plt.savefig(f'Scatter_{month}.png')

    plt.close('all')


def draw_KDE(y_data, month, KDE_path):
    mean = np.mean(y_data)
    mean = round(mean, 3)

    # 将 y 轴数据转换为 NumPy 数组
    y_array = np.array(y_data)

    percent5 = np.percentile(y_array, 5)
    percent5 = round(percent5, 3)
    percent25 = np.percentile(y_array, 25)
    percent25 = round(percent25, 3)
    median = np.percentile(y_array, 50)
    median = round(median, 3)
    percent75 = np.percentile(y_array, 75)
    percent75 = round(percent75, 3)
    percent95 = np.percentile(y_array, 95)
    percent95 = round(percent95, 3)

    # 使用高斯核密度估计
    kde = gaussian_kde(y_array)

    # 生成一系列 x 值，用于绘制曲线
    x_vals = np.linspace(min(y_array), max(y_array), 1000)

    # 计算每个 x 值的核密度估计值
    density_vals = kde(x_vals)

    # 绘制概率分布曲线
    plt.plot(x_vals, density_vals, color='red')

    plt.xlim(0, 12)
    plt.ylim(0, 1.7)
    plt.xlabel('score')
    plt.ylabel('Probability Density')
    plt.title('Probability Density Plot of '+month)
    plt.text(10, 1.4, f'   mean   = {str(mean)}')
    plt.text(10, 1.3, f'percent5  = {str(percent5)}')
    plt.text(10, 1.2, f'percent25 = {str(percent25)}')
    plt.text(10, 1.1, f'  median  = {str(median)}')
    plt.text(10, 1,   f'percent75 = {str(percent75)}')
    plt.text(10, 0.9, f'percent95 = {str(percent95)}')

    os.chdir(KDE_path)
    plt.savefig(f'KDE_{month}.png')

    plt.close('all')

    
def process(month, scatter_path, KDE_path):
    whole_score = get_score(month)
    draw_scatter(whole_score, month, scatter_path)
    draw_KDE(whole_score, month, KDE_path)

    return whole_score

if __name__ == '__main__':
    warnings.filterwarnings('ignore')

    month = ['202209', '202210', '202211', '202212', '202301', '202302', '202303']

    scatter_path = r'E:\QMH\L3\pro_Door\result\scatter'
    KDE_path = r'E:\QMH\L3\pro_Door\result\KDE'

    batch_size = 1024
    criterion = nn.MSELoss(reduction='sum').cuda()

    all_score = []

    for each_month in month:
        print('processing: '+each_month)
        whole_score = process(each_month, scatter_path, KDE_path)
        all_score += whole_score

    draw_scatter(all_score, 'all', scatter_path)
    draw_KDE(all_score, 'all', KDE_path)
    