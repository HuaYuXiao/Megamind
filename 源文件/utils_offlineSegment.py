import os
import pandas as pd
import numpy as np
from math import ceil
from datetime import datetime
# from keras import backend as K
# K.clear_session()
# from utils_lift import Stats_PerCarSeg
from tsmoothie.smoother import *


def Data_offlinesegment(dataset, paras, symbol):
    # dataset = dataset.loc[dataset['Time'][0][:10] + ' 07:00:00': dataset['Time'][0][:10] + ' 19:00:00']
    dataset = dataset.iloc[3600*20*7:3600*20*19]
    dataset['Time'] = pd.to_datetime(dataset['Time'],
                                     errors='coerce',
                                     format='%Y-%m-%d %H:%M:%S:%f')
    # dataset = dataset.reset_index()
    # dataset = dataset.rename(columns={'index': 'Time'})

    dataset.loc[dataset['Motor'] == 'NAN', 'Motor'] = np.nan
    dataset['Motor'] = dataset['Motor'].interpolate()
    dataset.loc[dataset['Brake'] == 'NAN', 'Brake'] = np.nan
    dataset['Brake'] = dataset['Brake'].interpolate()
    dataset.loc[dataset['Door'] == 'NAN', 'Door'] = np.nan
    dataset['Door'] = dataset['Door'].interpolate()
    dataset.loc[dataset['Motor'] == 'NAN', 'Motor'] = np.nan
    
    dataset = dataset.astype({'Motor':'float',
                              'Brake':'float',
                              'Safety':'float',
                              'Door':'float',
                              'Resv-1':'float',
                              'Resv-2':'float',
                              'Resv-3':'float',
                              'Distance':'float'})

    # dataset['Distance'] = dataset[['Distance']].values.astype(float)
    # dataset['Motor'] = dataset[['Motor']].values.astype(float)
    # dataset['Brake'] = dataset[['Brake']].values.astype(float)
    # dataset['Door'] = dataset[['Door']].values.astype(float)
    # dataset['Safety'] = dataset[['Safety']].values.astype(float)
    # dataset['Resv-1'] = dataset[['Resv-1']].values.astype(float)
    # dataset['Resv-2'] = dataset[['Resv-2']].values.astype(float)
    # dataset['Resv-3'] = dataset[['Resv-3']].values.astype(float)

    # use Kalman Filtering to smooth the data 
    smoother = KalmanSmoother(component='level_trend',
                              component_noise={'level': 0.1, 'trend': 0.1})
    
    dataset.loc[dataset['Distance'] >= 100,'Distance'] = np.nan # remove the outliers
    dataset.loc[dataset['Distance'] == 0,'Distance'] = np.nan # remove the outliers

    # calculate the abs velocity
    # dataset['Velocity'] = np.abs(dataset['Distance'].diff() / 0.05)
    # 用插值法补全缺失数据
    # dataset = dataset.interpolate().fillna(method='bfill')

    # calculate the abs velocity
    dataset['Velocity'] = np.abs(dataset['Distance'].diff(periods=20))
    
    # # 如果brake通道的缺失率在10%以下，才做切分，否则返回空。
    # if dataset['Brake'].isnull().sum()/dataset.shape[0] < 0.1: 
    # 用插值法补全缺失数据
    # dataset = dataset.interpolate().fillna(method='bfill')
    
    dataset.loc[dataset['Motor'] < 0.15,'Motor'] = 0
    dataset.loc[dataset['Brake'] < 0.15,'Brake'] = 0
    dataset.loc[dataset['Door'] < 0.025,'Door'] = 0
    dataset.loc[dataset['Safety'] < 0,'Safety'] = 0
    dataset.loc[dataset['Resv-1'] < 0.1,'Resv-1'] = 0
    dataset.loc[dataset['Resv-2'] < 0.1,'Resv-2'] = 0
    dataset.loc[dataset['Resv-3'] < 0,'Resv-3'] = 0
    dataset.loc[dataset['Distance'] < 0,'Distance'] = 0
    dataset.loc[dataset['Velocity'] < 0,'Velocity'] = 0

    values = dataset[['Motor','Brake','Safety','Door','Resv-1','Resv-2','Resv-3','Distance','Velocity']]
    # all smoothed sequences, if nan for a whole column, it will be 0
    smooth_seq = smoother.smooth(values.T).smooth_data.T
    dataset[['Motor_KF','Brake_KF','Safety_KF','Door_KF','Resv1_KF','Resv2_KF','Resv3_KF','Dist_KF','Vel_KF']] = smooth_seq

    # dataset['Motor_KF'] = dataset['Motor_KF'].apply(lambda x: np.nan if dataset['Motor'].isnull().all() else x)
    # dataset['Brake_KF'] = dataset['Brake_KF'].apply(lambda x: np.nan if dataset['Brake'].isnull().all() else x)
    # dataset['Safety_KF'] = dataset['Safety_KF'].apply(lambda x: np.nan if dataset['Safety'].isnull().all() else x)
    # dataset['Door_KF'] = dataset['Door_KF'].apply(lambda x: np.nan if dataset['Door'].isnull().all() else x)
    # dataset['Resv1_KF'] = dataset['Resv1_KF'].apply(lambda x: np.nan if dataset['Resv-1'].isnull().all() else x)        
    # dataset['Resv2_KF'] = dataset['Resv2_KF'].apply(lambda x: np.nan if dataset['Resv-2'].isnull().all() else x)
    # dataset['Resv3_KF'] = dataset['Resv3_KF'].apply(lambda x: np.nan if dataset['Resv-3'].isnull().all() else x)
    # dataset['Dist_KF'] = dataset['Dist_KF'].apply(lambda x: np.nan if dataset['Distance'].isnull().all() else x)
    # dataset['Vel_KF'] = dataset['Vel_KF'].apply(lambda x: np.nan if dataset['Velocity'].isnull().all() else x)

    dataset.loc[dataset['Motor_KF'] < 0,'Motor_KF'] = 0
    dataset.loc[dataset['Brake_KF'] < 0.15,'Brake_KF'] = 0
    dataset.loc[dataset['Safety_KF'] < 0,'Safety_KF'] = 0
    dataset.loc[dataset['Door_KF'] < 0,'Door_KF'] = 0
    dataset.loc[dataset['Resv1_KF'] < 0,'Resv1_KF'] = 0
    dataset.loc[dataset['Resv2_KF'] < 0,'Resv2_KF'] = 0
    dataset.loc[dataset['Resv3_KF'] < 0,'Resv3_KF'] = 0
    dataset.loc[dataset['Dist_KF'] < 0,'Dist_KF'] = 0
    dataset.loc[dataset['Vel_KF'] < 0.01,'Vel_KF'] = 0

        
    CarSeg_list = []
    DoorSeg_list = []

    # -1 indicates brake close and 1 indicates brake open
    dataset['carseg_flag'] = np.sign(dataset['Brake_KF']-0.01)
   
    if symbol==1:
        # series with -1 and 1, -1 indicates door close and 1 indicates door open
        dataset['doorseg_flag'] = np.sign(paras['thres_resv3']-dataset['Resv-3'])
    elif symbol==2:
        # series with -1 and 1, -1 indicates door close and 1 indicates door open
        dataset['doorseg_flag'] = np.sign(paras['Dooropen_SafetyI_range'][1]-dataset['Safety'])
    else:
        # -1 indicates brake open and 1 indicates brake close
        dataset['doorseg_flag'] = np.sign(0.01 - dataset['Brake_KF'])

    carseg_group = dataset[dataset['carseg_flag'] == 1].groupby((dataset['carseg_flag'] != 1).cumsum())
    doorseg_group = dataset[dataset['doorseg_flag'] == 1].groupby((dataset['doorseg_flag'] != 1).cumsum())
    
    for k, v in carseg_group:
        # Car motion cycle list
        CarSeg_list.append(v)

    for k, v in doorseg_group:
        # Door motion cycle list
        DoorSeg_list.append(v)

    # 删除第一个不完整的car cycle
    if len(CarSeg_list)>0:
        if CarSeg_list[0].iloc[0]['Brake_KF']>0.5:
            del (CarSeg_list[0])
            
    # 删除最后一个不完整的car cycle
    if len(CarSeg_list)>0:            
        if CarSeg_list[-1].iloc[-1]['Brake_KF']>0.5:
            del (CarSeg_list[-1])

    # 删除car segment中小于3s的cycle        
    CarSeg_list = list(filter(lambda x: len(x)>60, CarSeg_list))
    # 删除door segment中为空的cycle        
    DoorSeg_list = list(filter(lambda x: len(x)>0, DoorSeg_list))

    # 删除door segment中首尾segment
    if len(DoorSeg_list)>0:
        if (DoorSeg_list[0].iloc[0]['Time'] == dataset['Time'].iloc[0]) \
                & (DoorSeg_list[0].iloc[-1]['Time'] != dataset['Time'].iloc[-1]):
            del (DoorSeg_list[0])
                 
    if len(DoorSeg_list)>0:
        # 末尾小于20s的删除
        if (DoorSeg_list[-1].iloc[-1]['Time'] == dataset['Time'].iloc[-1]) \
                & (len(DoorSeg_list[-1])<400):
            del (DoorSeg_list[-1])            
    
    DoorSeg_list = list(filter(lambda x: len(x)>100, DoorSeg_list))
        
    # else:
    #     CarSeg_list = []
    #     DoorSeg_list = []

    return CarSeg_list, DoorSeg_list
