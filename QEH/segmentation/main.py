import pandas as pd
import glob
from tsmoothie.smoother import *
import pickle
import warnings
import time

from paras_lift import *
from function_QEH import *

warnings.filterwarnings('ignore')

total_time_start=time.time()

# Segment df
paras=paras_QEBL8

# 对于大部分电梯symbol = 0；对于医院2部电梯 symbol = 1
symbol = 1

CarSeg_list1 = []
DoorSeg_list1 = []
k = 0

for file_name in glob.glob('*.csv'):
    k+=1

    print(f'start processing {k} th file')
    print(file_name)
    df = pd.read_csv(file_name, engine='python', index_col = False)
    
    CarSeg_list, DoorSeg_list= Data_offlinesegment(df, paras, symbol)

    print(f'len(CarSeg_list): {len(CarSeg_list)}')
    print(f'len(DoorSeg_list): {len(DoorSeg_list)}')

    CarSeg_list1+=CarSeg_list
    DoorSeg_list1+=DoorSeg_list

    print(f'the {k} th segment list is added!')

    print(f'len(CarSeg_list1): {len(CarSeg_list1)}')
    print(f'len(DoorSeg_list1): {len(DoorSeg_list1)}')

print('start saving the list...')

# Save the list
with open('QEH_L8_Car_202305_py39', 'wb') as f:
    pickle.dump(CarSeg_list1, f)
    print('save log of car successful!')

with open('QEH_L8_Door_202305_py39', 'wb') as f:
    pickle.dump(DoorSeg_list1, f)
    print('save log of door successful!')

print('all finished!')
