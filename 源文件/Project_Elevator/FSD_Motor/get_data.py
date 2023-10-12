import pandas as pd

from sources import pre_data
import os

path_name = r'F:\data\FSD\L1'
file_name = 'FSD_L1_car_202204_py39'
component_name = 'Motor'
data_frame = pre_data.pre_data(path_name=path_name, file_name=file_name, component_name=component_name, max_length=600)


# os.chdir(path_name)
# data_frame = pd.read_csv('Door_KF_FSD_L1_Door_202210_py39.csv')
os.chdir(r'F:\Project_Elevator\FSD_Motor\data')
pre_data.normalization(data_frame, input_size=600, file_name='FSD_Motor_KF_202204')
