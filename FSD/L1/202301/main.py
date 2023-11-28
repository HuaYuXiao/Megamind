import pandas as pd
import glob
from tsmoothie.smoother import *
import pickle
import warnings
import os

from paras_lift import *
from function import *


warnings.filterwarnings('ignore')

# Segment df
paras=paras_FSDL1
symbol = 0

CarSeg_list1 = []
DoorSeg_list1 = []
k = 0

# os.chdir("202301/")
for file_name in glob.glob('*.csv'):
    k+=1

    print(f'start processing {k} th file')
    print(file_name)
    df = pd.read_csv(file_name, engine='python', index_col = False)
    
    # 对于大部分电梯symbol = 0；对于医院2部电梯 symbol = 1
    CarSeg_list, DoorSeg_list = Data_offlinesegment(df, paras, symbol)

    print(f'len(CarSeg_list): {len(CarSeg_list)}, len(DoorSeg_list): {len(DoorSeg_list)}')

    CarSeg_list1+=CarSeg_list
    DoorSeg_list1+=DoorSeg_list

    print(f'the {k} th file proceeded finished!')

    print(f'len(CarSeg_list1): {len(CarSeg_list1)}, len(DoorSeg_list1): {len(DoorSeg_list1)}')

print('start saving the list...')

# Save the list
# os.chdir("pickle/")
with open('FSD_L1_CarSegList_202301', 'wb') as f:
    pickle.dump(CarSeg_list1, f)
    print('save log of car successful!')

with open('FSD_L1_DoorSegList_202301', 'wb') as f:
    pickle.dump(DoorSeg_list1, f)
    print('save log of door successful!')
