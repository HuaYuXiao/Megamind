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


def get_abbomal(file_name):
    abnormal_list = []

    if test_flag:
        if file_name.find('202209') != -1:
            abnormal_list = [1649, 1821, 16929, 38564]
        elif file_name.find('202210') != -1:
            abnormal_list = [1904, 2890, 2914, 11403, 17404, 24275, 31492, 45380]
        elif file_name.find('202211') != -1:
            abnormal_list = [37900, 38403, 39496]
        elif file_name.find('202212') != -1:
            abnormal_list = [3730, 7266, 17419, 25232, 28126, 37932, 38836, 42713, 42714, 42890, 42985, 42997, 43262, 43319, 44363, 45206, 45218]
        elif file_name.find('202301') != -1:
            abnormal_list = [210, 4532, 6181, 6629, 6699, 6850, 9762, 11912, 12355, 23498, 25803, 27315, 29836, 30195, 33640, 35332, 38573, 44994, 45119, 47610, 51451, 51536, 53841]
        elif file_name.find('202302') != -1:
            abnormal_list = [756, 1319, 1616, 2842, 2843, 3108, 3113, 3153, 3183, 3184, 3206, 3207, 3216, 3220, 3226, 3228, 4759, 5220, 6201, 6216, 6428, 8710, 9084, 11322, 13619, 17634, 18781, 20081, 21303, 21328, 22736, 25655, 26202, 27311, 28233, 28326, 29686, 30888, 31434, 31591, 31770, 32074, 32354, 33552, 35562, 35911, 36507, 36677, 36847, 37716, 38018, 38071, 38077, 38410, 38552, 40646, 40934, 41650, 41771, 41797, 43282, 43284, 46218, 46261, 46262, 46453, 47105, 47801, 48713, 49212]
        elif file_name.find('202303') != -1:
            abnormal_list = [38, 39, 41, 286, 468, 502, 665, 716, 749, 812, 905, 906, 1020, 1021, 1031, 1069, 1129, 1137, 1191, 1524, 1525, 1625, 1757, 1759, 1801, 2080, 2215, 2235, 2465, 2525, 2589, 2595, 2617, 2646, 2659, 2729, 2753, 2755, 2783, 2832, 2876, 2925, 2960, 3158, 3225, 3825, 3944, 5151, 14074, 14996, 16796, 17343, 17456, 17457, 17516, 17529, 17593, 17628, 17677, 17832, 17864, 18578, 18630, 18682, 18767, 18768, 19041, 19094, 19095, 19202, 19211, 19216, 19420, 19487, 19587, 19593, 19595, 19631, 22351, 25609, 30346, 30347, 36097, 39712, 41184, 43595]

    if file_name.find('202304') != -1:
        abnormal_list = [1906, 10880, 13476, 20543, 23000, 23108, 23637, 25521, 38467, 38691, 42471, 44363, 45213, 45488]
    elif file_name.find('202305') != -1:
        abnormal_list = [7458, 9020, 9021, 10955, 12619, 12898, 18500, 20145, 24294, 25039, 30005, 31903, 32078, 32330, 32399, 38598, 38605]
    elif file_name.find('202306') != -1:
        abnormal_list = [14800, 37012]

    return abnormal_list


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


def plot_long(test_seq, normalize, i, sub_no, sub_seq):
    # 创建画布和子图
    _, ax = plt.subplots()
    # 绘制上半部分
    ax.plot(test_seq, color='blue', label='Original Sequence')
    ax.plot(normalize, color='red', label='Normalized Sequence')
    # 设置标题和图例
    ax.set_title(str(i)+'-'+str(sub_no)+' '+str(len(sub_seq)))
    ax.legend()
    # 显示图形
    os.chdir(fig_path)
    plt.savefig(str(i)+'-'+str(sub_no)+' '+str(len(test_seq))+'.png')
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
    # 获取当月异常样本序号集
    abnormal_list = get_abbomal(file_name)

    # 改变当前工作目录到指定的路径
    os.chdir(path_name)
    # 读取pickle文件
    dataset_raw = pd.read_pickle(file_name)

    normal = []
    index = []

    for i in trange(len(dataset_raw)):
        # 检查该样本是否为异常，如果异常则跳过
        if i in abnormal_list:
            continue

        seq = dataset_raw[i]
        test_seq = seq['Door']

        if len(test_seq) < window_size:
            # 过滤小电流无效样本
            if max(test_seq) < threshold_max:
                continue

            normalize = test_seq.copy()
            if not isinstance(test_seq, list):
                test_seq = test_seq.tolist()
            if not isinstance(normalize, list):
                normalize = normalize.tolist()
            # 计算需要补充的0的数量
            padding_length = input_size - len(test_seq)
            normalize.extend([0] * padding_length)

            if test_flag:
                plot_short(test_seq, normalize, i)

            normal += normalize
            index.append(i)

        if len(test_seq) > window_size:
            for j in range(0, len(test_seq), window_size):
                sub_no = int(j/window_size)
                sub_seq = test_seq[j:j + window_size]

                # 过滤小电流无效样本
                if max(sub_seq) < threshold_max:
                    continue

                normalize = sub_seq.copy()
                if not isinstance(test_seq, list):
                    test_seq = test_seq.tolist()
                if not isinstance(normalize, list):
                    normalize = normalize.tolist()
                # 计算需要补充的0的数量
                padding_length = input_size - len(sub_seq)
                normalize.extend([0] * padding_length)

                if test_flag:
                    plot_long(test_seq, normalize, i, sub_no, sub_seq)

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

    # 判断是否为空的阈值
    threshold_max = 0.8
    window_size = 120
    input_size = 400

    if check_platform() == 0:
        pickle_path = r'E:\QMH\L3\pro_door_new\pickle'
        fig_path = r'E:\QMH\L3\pro_door_new\figure_watch'
        normal_path = r'E:\QMH\L3\pro_door_new\data\normal'
        index_path = r'E:\QMH\L3\pro_door_new\data\index'
    elif check_platform() == 2: 
        pickle_path = r'/Volumes/T7 Shield/QMH/L3/pro_door_new/pickle'
        fig_path = r'/Volumes/T7 Shield/QMH/L3/pro_door_new/figure_test'
        normal_path = r'/Volumes/T7 Shield/QMH/L3/pro_door_new/data/normal'
        index_path = r'/Volumes/T7 Shield/QMH/L3/pro_door_new/data/index'

    for file_name in os.listdir(pickle_path):
        if file_name.find('.') == -1:
            print(file_name)
            pre_data(pickle_path, file_name)

    # pre_data(pickle_path, 'QMH_L3_Door_202303', test_flag)
    