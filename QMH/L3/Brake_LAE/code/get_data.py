import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from tqdm import trange
import platform


def get_abnormal(month):
    abnormal_list = []

    if test_flag:
        if month == '202301':
            abnormal_list = [22612,25231,50390]
        elif month == '202302':
            abnormal_list = [18088,21442,21443,25439,31034,32534,32525,33103,33680,41029,47713]
        elif month == '202303':
            abnormal_list = [2168,6919,8000,12655,12656,12692,13501,13502,13503,13506,13521,14225,15109,15110,15114,15185,15186,15187,15193,15194,15195,15199,15200,15210,15202,21195,24357,24489,28787,30378,32650,32651,32652,32653,32654,43655,32656,32658,32659,32662,32554,32665,32673,32680,32684,32693,32696,32713,32714,32716,32717,32718,32719,32720,32721,32727,32728,32729,32730,32732,32734,32736,32738,32739,32740,32750,36252,36431,36714,36763,37450]

    if month == '202304':
        abnormal_list = [1791,1801,1803,1804,1806,1811,1812,1815,1817,1818,1819,1820,1823,1824,2202,5607,5852,5888,5895,5909,5910,5911,7236,8208,9852,13743,20510,]
    elif month == '202305':
        abnormal_list = [427,2061,3031,3032,3174,4020,4968,11251,11341,11732,11781,12052,12058,12381,12417,12468,12471,12472,12473,13981,14307,14312,14317,14321,14326,14338,14380,14453,14504,14535,14605,14906,15919,20490,20529,20559,21843,23029,23884,25046,26500,26570,27054,27057,27320,27918]

    return abnormal_list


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


def pre_data(month):
    # 改变当前工作目录到指定的路径
    path_name = fr'E:\QMH\L3\{month}\pickle'
    file_name = f'QMH_L3_Car_{month}'
    os.chdir(path_name)
    # 读取pickle文件
    dataset_raw = pd.read_pickle(file_name)

    normal = []
    index = []

    abnormal_list = get_abnormal(month)
    for i in trange(len(dataset_raw)):
        # 检查该样本是否为异常，如果异常则跳过
        if len(abnormal_list) >0 and i not in abnormal_list:
            continue

        seq = dataset_raw[i]
        test_seq = seq['Brake']

        # 使用线性插值将序列拉伸到指定长度
        test_seq = np.interp(np.linspace(0, 1, input_size),
                                       np.linspace(0, 1, len(test_seq)),
                                       test_seq)
        # test_seq = test_seq.tolist()

        normalize = test_seq.copy()
        # 将数据缩放到[0,1]之间
        normalize /= np.max(test_seq)
        normalize = normalize.tolist()

        # if test_flag:
        #     plot(test_seq, normalize, i)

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

    pickle_path = r'E:\QMH\L3\Motor_LAE\pickle'
    fig_path = r'E:\QMH\L3\pro_door_new\figure_new'
    normal_path = r'E:\QMH\L3\Brake_LAE\data\normal'
    index_path = r'E:\QMH\L3\Brake_LAE\data\index'

    for month in ['202301', '202302', '202303','202304','202305']:
        print(month)
        pre_data(month)
