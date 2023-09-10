import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from tqdm import trange


def plot_short(test_seq, normalize, i):
    # 创建画布和子图
    _, ax = plt.subplots()
    # 绘制上半部分
    ax.plot(test_seq, color='blue', label='Original Sequence')
    ax.plot(normalize, color='red', label='Normalized Sequence')
    # 设置标题和图例
    ax.set_title(str(i)+' '+str(len(test_seq)))
    ax.legend()
    # 显示图形
    os.chdir(fig_path)
    plt.savefig(str(i)+' '+str(len(test_seq))+'.png')
    plt.close()


def save_csv(file_name, normal, index):
    # 将数据保存到csv文件中
    normal = pd.DataFrame(normal)
    os.chdir(normal_path)
    normal.to_csv('normal_'+file_name+'.csv', index=False)
    print('normal saved')

    index = pd.DataFrame(index)
    os.chdir(index_path)
    index.to_csv('index_'+file_name+'.csv', index=False)
    print('index saved')


def pre_data(path_name, file_name):
    # 改变当前工作目录到指定的路径
    os.chdir(path_name)
    # 读取pickle文件
    dataset_raw = pd.read_pickle(file_name)

    normal = []
    index = []

    for i in trange(len(dataset_raw)):
        seq = dataset_raw[i]
        test_seq = seq['Door']

        if max(test_seq) < threshold_max:
            continue

        normal += test_seq
        index.append(i)

    normal = np.array(normal)
    # normal = np.reshape(normal, (-1, input_size))
    normal = pd.DataFrame(normal)
    # 将NaN值替换为0
    normal.fillna(0, inplace=True)

    if not test_flag:
        save_csv(file_name, normal, index)

if __name__ == '__main__':
    # 是否为测试情况，测试只画图不存csv
    test_flag = True

    # 判断是否为空的阈值
    threshold_max = 0.1
    window_size = 120
    input_size = 400

    pickle_path = r'E:\PV\pro_Door\pickle'
    fig_path = r'E:\PV\pro_Door\figure_watch'
    normal_path = r'E:\PV\pro_Door\data\normal'
    index_path = r'E:\PV\pro_Door\data\index'

    for file_name in os.listdir(pickle_path):
        if file_name.find('.') == -1:
            print(file_name)
            pre_data(pickle_path, file_name)

    # pre_data(pickle_path, 'QMH_L3_Door_202303', test_flag)
    