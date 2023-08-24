import os
import pickle
import matplotlib.pyplot as plt
from tqdm import trange
import pandas as pd
import warnings


from function_WCH import *


def process(floor, month):
    print('processing: ', floor, month)
    pickle_path = fr'E:\WCH\{floor}\{month}\pickle'
    fig_path = fr'E:\WCH\{floor}\{month}\fig_door'
    
    # 如果输出文件夹不存在，则创建它
    if not os.path.exists(fig_path):
        os.makedirs(fig_path)
    # 检查文件夹是否非空
    elif os.listdir(fig_path):  
        print('\033[33m'+fig_path+' is not empty\033[0m')
        # return
    
    os.chdir(pickle_path)
    with open(f'WCH_{floor}_Door_{month}', 'rb') as f:
        dataset = pickle.load(f)

    os.chdir(fig_path)
    for i in trange(100):
        seq = dataset[i]
        seq['Time'] = pd.to_datetime(seq['Time'])
        seq=seq.set_index('Time')

        PlotOneBrake(seq, f'WCH_{floor}_{month}', i)

        plt.savefig('WCH_'+floor+'_'+month+'_#'+str(i)+'.png', bbox_inches='tight')
        plt.close('all')


if __name__ == '__main__':
    warnings.filterwarnings('ignore')

    # 楼层和月份的列表
    floors = ['L1', 'L2', 'L9']
    months = ['202301', '202302', '202303', '202304', '202305', '202306']

    for floor in floors:
        for month in months:
            try:
                process(floor, month)
            except EOFError:
                print('\033[31mEOFError: Ran out of input\033[0m')
            except TypeError:
                print("\033[31mTypeError: a bytes-like object is required, not '_io.BufferedReader'\033[0m")
            except ModuleNotFoundError:
                print("\033[31mModuleNotFoundError: No module named 'pandas.core.indexes.numeric'\033[0m")
            # except _pickle.UnpicklingError:
            #     print('\033[31m_pickle.UnpicklingError: invalid load key, '\x00'.\033[0m')
            #     continue
