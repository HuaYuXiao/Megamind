import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from tqdm import trange
import platform


def check_platform():
    # Get the name of the current operating system
    os_name = platform.system()

    # Check the operating system
    if os_name == "Windows":
        return 0
    elif os_name == "Linux":
        return 1
    elif os_name == "Darwin":
        return 2
    else:
        print("Unknown operating system:", os_name)


def plot(test_seq, normalize, i):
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


def pre_data(path_name, file_name, test_flag):
    # 改变当前工作目录到指定的路径
    os.chdir(path_name)
    # 读取pickle文件
    dataset_raw = pd.read_pickle(file_name)

    normal = []
    index = []

    for i in trange(len(dataset_raw)):
        seq = dataset_raw[i]
        test_seq = seq['Brake']

        # 使用线性插值将序列拉伸到指定长度
        test_seq = np.interp(np.linspace(0, 1, input_size),
                                       np.linspace(0, 1, len(test_seq)),
                                       test_seq)

        normalize = test_seq.copy()
        # 将数据缩放到[0,1]之间
        normalize /= np.max(test_seq)
        test_seq = test_seq.tolist()
        normalize = normalize.tolist()

        if test_flag:
            plot(test_seq, normalize, i)

        normal += normalize
        index.append(i)

    normal = np.array(normal)
    normal = np.reshape(normal, (-1, input_size))
    normal = pd.DataFrame(normal)
    # 将NaN值替换为0
    normal.fillna(0, inplace=True)

    if not test_flag:
        save_csv(file_name, normal, index)


if __name__ == '__main__':
    # 是否为测试情况，测试只画图不存csv
    test_flag = False

    input_size = 80

    if check_platform() == 0:
        pickle_path = r'E:\QMH\L3\Motor_LAE\pickle'
        fig_path = r'E:\QMH\L3\pro_door_new\figure_new'
        normal_path = r'E:\QMH\L3\Brake_LAE\data\normal'
        index_path = r'E:\QMH\L3\Brake_LAE\data\index'
    elif check_platform() == 2: 
        pickle_path = r'/Volumes/T7 Shield/QMH/L3/pro_Motor/pickle'
        fig_path = r'/Volumes/T7 Shield/QMH/L3/pro_Brake/figure_test'
        normal_path = r'/Volumes/T7 Shield/QMH/L3/pro_Brake/data/normal'
        index_path = r'/Volumes/T7 Shield/QMH/L3/pro_Brake/data/index'

    for file_name in os.listdir(pickle_path):
        if file_name.find('.') == -1:
            print(file_name)
            pre_data(pickle_path, file_name, test_flag)

    # pre_data(pickle_path, 'QMH_L3_Car_202301', test_flag)
    