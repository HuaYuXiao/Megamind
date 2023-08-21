import os
import pickle
import matplotlib.pyplot as plt
from tqdm import trange
import pandas as pd
import warnings


from function_PV import *


def process(floor, month):
    print('processing: ', floor, month)
    pickle_path = fr'E:\PV\{floor}\{month}\pickle'
    fig_path = fr'E:\PV\{floor}\{month}\fig_door'
    
    # 如果输出文件夹不存在，则创建它
    if not os.path.exists(fig_path):
        os.makedirs(fig_path)
    # 检查文件夹是否非空
    elif os.listdir(fig_path):  
        print(f"{fig_path} is not empty, skip")
        return
    
    os.chdir(pickle_path)
    with open(f'PV_{floor}_Door_{month}', 'rb') as f:
        dataset = pickle.load(f)

    os.chdir(fig_path)
    for i in trange(100):
        seq = dataset[i]
        seq['Time'] = pd.to_datetime(seq['Time'])
        seq=seq.set_index('Time')

        PlotOneBrake(seq, 'PV_{floor}_{month}', i)

        plt.savefig('PV_'+floor+'_'+month+'_#'+str(i)+'.png', bbox_inches='tight')
        plt.close('all')


if __name__ == '__main__':
    warnings.filterwarnings('ignore')


    # 楼层和月份的列表
    floors = ['T1L1', 'T1L2', 'T2L1', 'T2L2']
    months = ['202301', '202302', '202303', '202304', '202305', '202306']

    for floor in floors:
        for month in months:
            process(floor, month)
