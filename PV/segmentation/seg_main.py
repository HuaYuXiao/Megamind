import pandas as pd
import glob
import pickle
import warnings
import os
from tqdm import tqdm


from paras_lift import *
from function_PV import *


warnings.filterwarnings('ignore')

# 楼层和月份的列表
floors = ['T1L1', 'T1L2', 'T2L1', 'T2L2']
months = ['202301', '202302', '202303', '202304', '202305', '202306']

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
            print(f"{output_directory} is not empty, skip")
            continue

        # Segment df
        if floor == 'T1L1':
            paras = paras_PVTower1L1
        elif floor == 'T1L2':
            paras = paras_PVTower1L2
        elif floor == 'T2L1':
            paras = paras_PVTower2L1
        elif floor == 'T2L2':
            paras = paras_PVTower2L2
        else:
            print(f"Unknown floor: {floor}")
            continue
        
        # 对于大部分电梯 symbol = 0；对于医院2部电梯 symbol = 1；没有采集到resv3的情况 
        symbol = 0

        CarSeg_list1 = []
        DoorSeg_list1 = []

        os.chdir(input_directory)
        # 使用tqdm来显示进度条和文件名
        for file_name in tqdm(glob.glob('*.csv')):            
            df = pd.read_csv(file_name, engine='python', index_col=False)

            CarSeg_list, DoorSeg_list = Data_offlinesegment(df, paras, symbol)

            CarSeg_list1 += CarSeg_list
            DoorSeg_list1 += DoorSeg_list

        print(f'len(CarSeg_list1): {len(CarSeg_list1)}, len(DoorSeg_list1): {len(DoorSeg_list1)}')

        os.chdir(output_directory)
        
        # Save the list
        with open(f'PV_{floor}_Car_{month}', 'wb') as f:
            pickle.dump(CarSeg_list1, f)
        with open(f'PV_{floor}_Door_{month}', 'wb') as f:
            pickle.dump(DoorSeg_list1, f)
