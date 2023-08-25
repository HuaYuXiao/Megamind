import pandas as pd
import glob
import pickle
import warnings
import os
from tqdm import tqdm
import matplotlib as mpl


from function_PV import *


def process(floor, month):
    for floor in floors:
        for month in months:
            print('processing: ', floor, month)
            input_directory = fr'E:\PV\{floor}\{month}\rawcsv'
            output_directory = fr'E:\PV\{floor}\{month}\pickle'
            
            # 如果输出文件夹不存在，则创建它
            if not os.path.exists(output_directory):
                os.makedirs(output_directory)
            # 检查文件夹是否非空
            elif os.listdir(output_directory):  
                print(f"{output_directory} is not empty")
                # return

            # CarSeg_list1 = []
            DoorSeg_list1 = []

            os.chdir(input_directory)
            # 使用tqdm来显示进度条和文件名
            for file_name in tqdm(glob.glob('*.csv')):            
                df = pd.read_csv(file_name, engine='python', index_col=False)

                df = preprocess(df)

                DoorSeg_list = seg_door(df, floor)
                DoorSeg_list1 += DoorSeg_list

                # CarSeg_list = seg_car(df)
                # CarSeg_list1 += CarSeg_list
        
            # print(f'len(Door): {len(DoorSeg_list1)}, len(Car): {len(CarSeg_list1)}')

            os.chdir(output_directory)
            # Save the list
            with open(f'PV_{floor}_Door_{month}', 'wb') as f:
                pickle.dump(DoorSeg_list1, f)            
            # with open(f'PV_{floor}_Car_{month}', 'wb') as f:
            #     pickle.dump(CarSeg_list1, f)



if __name__ == '__main__':
    warnings.filterwarnings('ignore')
    mpl.rcParams['agg.path.chunksize'] = 10000

    # 楼层和月份的列表
    floors = ['T1L1', 'T1L2', 'T2L1', 'T2L2']
    months = ['202301', '202302', '202303', '202304', '202305', '202306']

    for floor in floors:
        for month in months:
            process(floor, month)
