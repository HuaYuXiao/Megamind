import pandas as pd

from sources import pre_data
import os

path_name = r'F:\data\FSD\L1'
file_name = 'FSD_L1_Door_202210_py39'
component_name = 'Door_KF'
# data_frame = pre_data.pre_data(path_name=path_name, file_name=file_name, component_name=component_name)


os.chdir(path_name)
data_frame = pd.read_csv('Door_KF_FSD_L1_Door_202210_py39.csv')
os.chdir(r'F:\Project_Elevator\FSD_Door\data')
pre_data.normalization(data_frame, file_name='FSD_Door_KF_202210')
