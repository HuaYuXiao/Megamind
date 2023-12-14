import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import matplotlib.pyplot as plt


# 指定目标长度
desired_length = 800


def pre_data(path_name, file_name):
    index = []
    normal_seq = []

    # 改变当前工作目录到指定的路径
    os.chdir(path_name)
    # 读取pickle文件
    dataset_raw = pd.read_pickle(file_name)

    for i in range(len(dataset_raw)):
        seq = dataset_raw[i]

        test_seq = seq['Motor']

        # 使用线性插值将序列拉伸到指定长度
        # interpolated_sequence = test_seq.interpolate(method='linear')
        stretched_sequence = np.interp(np.linspace(0, 1, desired_length),
                                       np.linspace(0, 1, len(test_seq)),
                                       test_seq)

        normalize = stretched_sequence
        # 将数据缩放到[0,1]之间
        normalize /= np.max(stretched_sequence)

        test_seq = test_seq.tolist()
        stretched_sequence = stretched_sequence.tolist()
        normalize = normalize.tolist()

        # # 创建画布和子图
        # fig, ax = plt.subplots()
        # # 绘制上半部分
        # ax.plot(test_seq, color='blue', label='Original Sequence')
        # ax.plot(stretched_sequence, color='red', label='Stretched Sequence')
        # ax.legend()
        # ax2=ax.twinx()
        # ax2.plot(normalize, color='green', label='Normalized Sequence')
        # # 设置标题和图例
        # ax.set_title('Preprocess')
        # ax2.legend()
        # # 显示图形
        # plt.show()

        normal_seq += normalize
        index.append(i)

    normal_seq=np.array(normal_seq)
    normal_seq=np.reshape(normal_seq,(-1,800))
    normal_seq = pd.DataFrame(normal_seq)
    # 将NaN值替换为0
    normal_seq.fillna(0, inplace=True)
    index = pd.DataFrame(index)

    # 将数据保存到csv文件中
    os.chdir(r'E:\QMH\L3\pro_Motor\data\all')
    normal_seq.to_csv(file_name+'.csv', index=False)
    print('normal finish')

    os.chdir(r'E:\QMH\L3\pro_Motor\data\index_AI')
    index.to_csv('Index_'+file_name+'.csv', index=False)
    print('index finish')


if __name__ == '__main__':
    folder_path = r'E:\QMH\L3\pro_Motor\data\pickle'

    for file_name in os.listdir(folder_path):
        print(file_name)
        pre_data(path_name=folder_path, file_name=file_name)

