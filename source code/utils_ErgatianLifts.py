#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Jun 30 13:13:11 2021

@author: chaisongjian
"""
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
from tsmoothie.smoother import *


## 序列切割函数，返回 CarSeg_list, DoorSeg_list
#%%
###################################################
############## New Segmentation ################
###################################################
def Data_segment(dataset):

    dataset = dataset.reset_index()
    # dataset = dataset.rename(columns={'index': 'Time'})
    
    
    # use Kalman Filtering to smooth the data 
    smoother = KalmanSmoother(component='level_trend',
                          component_noise={'level': 0.1, 'trend': 0.1})    
    
    dataset.loc[dataset['Distance'] >= 180,'Distance'] = np.nan # remove the outliers
    dataset.loc[dataset['Distance'] == 0,'Distance'] = np.nan # remove the outliers

    # dataset['Velocity'] = np.abs(dataset['Distance'].diff() / 0.05)  # calculate the abs velocity
    # dataset = dataset.interpolate().fillna(method='bfill') # 用插值法补全缺失数据  

    dataset['Velocity'] = np.abs(dataset['Distance'].diff(periods=20))  # calculate the abs velocity
    dataset = dataset.interpolate().fillna(method='bfill') # 用插值法补全缺失数据  
    
    dataset.loc[dataset['Motor'] < 0.15,'Motor'] = 0
    dataset.loc[dataset['Brake'] < 0.15,'Brake'] = 0
    dataset.loc[dataset['Door'] < 0.1,'Door'] = 0
    dataset.loc[dataset['Safety'] < 0,'Safety'] = 0
    dataset.loc[dataset['Resv-1'] < 0.1,'Resv-1'] = 0
    dataset.loc[dataset['Resv-2'] < 0.1,'Resv-2'] = 0
    dataset.loc[dataset['Resv-3'] < 0,'Resv-3'] = 0
    dataset.loc[dataset['Distance'] < 0,'Distance'] = 0
    dataset.loc[dataset['Velocity'] < 0,'Velocity'] = 0
    
    values = dataset[['Motor','Brake','Safety','Door','Resv-1','Resv-2','Resv-3','Distance','Velocity']]
    smooth_seq = smoother.smooth(values.T).smooth_data.T # all smoothed sequences, if nan for a whole column, it will be 0.   
    dataset[['Motor_KF','Brake_KF','Safety_KF','Door_KF','Resv1_KF','Resv2_KF','Resv3_KF','Dist_KF','Vel_KF']] = smooth_seq
    

    
    dataset['Motor_KF'] = dataset['Motor_KF'].apply(lambda x: np.nan if dataset['Motor'].isnull().all() else x)
    dataset['Brake_KF'] = dataset['Brake_KF'].apply(lambda x: np.nan if dataset['Brake'].isnull().all() else x)
    dataset['Safety_KF'] = dataset['Safety_KF'].apply(lambda x: np.nan if dataset['Safety'].isnull().all() else x)
    dataset['Door_KF'] = dataset['Door_KF'].apply(lambda x: np.nan if dataset['Door'].isnull().all() else x)
    dataset['Resv1_KF'] = dataset['Resv1_KF'].apply(lambda x: np.nan if dataset['Resv-1'].isnull().all() else x)        
    dataset['Resv2_KF'] = dataset['Resv2_KF'].apply(lambda x: np.nan if dataset['Resv-2'].isnull().all() else x)
    dataset['Resv3_KF'] = dataset['Resv3_KF'].apply(lambda x: np.nan if dataset['Resv-3'].isnull().all() else x)
    dataset['Dist_KF'] = dataset['Dist_KF'].apply(lambda x: np.nan if dataset['Distance'].isnull().all() else x)
    dataset['Vel_KF'] = dataset['Vel_KF'].apply(lambda x: np.nan if dataset['Velocity'].isnull().all() else x)

    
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
    
    # dataset['doorseg_flag'] = np.sign(0.05-dataset['Resv-3']) # series with -1 and 1, -1 indicates door close and 1 indicates door open
    dataset['carseg_flag'] = np.sign(dataset['Brake_KF']-0.01) # -1 indicates brake close and 1 indicates brake open
    dataset['doorseg_flag'] = np.sign(0.01 - dataset['Brake_KF']) # -1 indicates brake open and 1 indicates brake close
    
    carseg_group = dataset[dataset['carseg_flag'] == 1].groupby((dataset['carseg_flag'] != 1).cumsum())
    doorseg_group = dataset[dataset['doorseg_flag'] == 1].groupby((dataset['doorseg_flag'] != 1).cumsum())
    
    for k, v in carseg_group:
        
        CarSeg_list.append(v)  # Car motion cycle list

    for k, v in doorseg_group:
        
        DoorSeg_list.append(v)  # Door motion cycle list
    


    # 删除第一个不完整的car cycle
    if len(CarSeg_list)>0:
        if CarSeg_list[0].iloc[0]['Brake_KF']>0.5:
    
            del (CarSeg_list[0])
            
    # 删除最后一个不完整的car cycle
            
    if len(CarSeg_list)>0:            
        if CarSeg_list[-1].iloc[-1]['Brake_KF']>0.5:
    
            del (CarSeg_list[-1])
            
    # 删除car segment中小于6s的cycle        
    CarSeg_list = list(filter(lambda x: len(x)>120, CarSeg_list))
    # 删除door segment中为空的cycle        
    DoorSeg_list = list(filter(lambda x: len(x)>0, DoorSeg_list))
    # 删除door segment中首尾segment     
    if len(DoorSeg_list)>0:
     
        if (DoorSeg_list[0].iloc[0]['Time'] == dataset['Time'].iloc[0]) & (DoorSeg_list[0].iloc[-1]['Time'] != dataset['Time'].iloc[-1]):
            del (DoorSeg_list[0])
                 
    if len(DoorSeg_list)>0:
  
        if (DoorSeg_list[-1].iloc[-1]['Time'] == dataset['Time'].iloc[-1]) & (len(DoorSeg_list[-1])<400): # 末尾小于20s的删除
            del (DoorSeg_list[-1])            

    




    return CarSeg_list, DoorSeg_list







def Data_segmentV2(dataset, paras):
    
    dataset = dataset.reset_index()
    # dataset = dataset.rename(columns={'index': 'Time'})
    
    
    # use Kalman Filtering to smooth the data 
    smoother = KalmanSmoother(component='level_trend',
                          component_noise={'level': 0.1, 'trend': 0.1})    
    
    dataset.loc[dataset['Distance'] >= 180,'Distance'] = np.nan # remove the outliers
    dataset.loc[dataset['Distance'] == 0,'Distance'] = np.nan # remove the outliers

    # dataset['Velocity'] = np.abs(dataset['Distance'].diff() / 0.05)  # calculate the abs velocity
    # dataset = dataset.interpolate().fillna(method='bfill') # 用插值法补全缺失数据  

    dataset['Velocity'] = np.abs(dataset['Distance'].diff(periods=20))  # calculate the abs velocity
    dataset = dataset.interpolate().fillna(method='bfill') # 用插值法补全缺失数据  
    
    dataset.loc[dataset['Motor'] < 0.15,'Motor'] = 0
    dataset.loc[dataset['Brake'] < 0.15,'Brake'] = 0
    dataset.loc[dataset['Door'] < 0.1,'Door'] = 0
    dataset.loc[dataset['Safety'] < 0,'Safety'] = 0
    dataset.loc[dataset['Resv-1'] < 0.1,'Resv-1'] = 0
    dataset.loc[dataset['Resv-2'] < 0.1,'Resv-2'] = 0
    dataset.loc[dataset['Resv-3'] < 0,'Resv-3'] = 0
    dataset.loc[dataset['Distance'] < 0,'Distance'] = 0
    dataset.loc[dataset['Velocity'] < 0,'Velocity'] = 0
    
    values = dataset[['Motor','Brake','Safety','Door','Resv-1','Resv-2','Resv-3','Distance','Velocity']]
    smooth_seq = smoother.smooth(values.T).smooth_data.T # all smoothed sequences, if nan for a whole column, it will be 0.   
    dataset[['Motor_KF','Brake_KF','Safety_KF','Door_KF','Resv1_KF','Resv2_KF','Resv3_KF','Dist_KF','Vel_KF']] = smooth_seq
    

    
    dataset['Motor_KF'] = dataset['Motor_KF'].apply(lambda x: np.nan if dataset['Motor'].isnull().all() else x)
    dataset['Brake_KF'] = dataset['Brake_KF'].apply(lambda x: np.nan if dataset['Brake'].isnull().all() else x)
    dataset['Safety_KF'] = dataset['Safety_KF'].apply(lambda x: np.nan if dataset['Safety'].isnull().all() else x)
    dataset['Door_KF'] = dataset['Door_KF'].apply(lambda x: np.nan if dataset['Door'].isnull().all() else x)
    dataset['Resv1_KF'] = dataset['Resv1_KF'].apply(lambda x: np.nan if dataset['Resv-1'].isnull().all() else x)        
    dataset['Resv2_KF'] = dataset['Resv2_KF'].apply(lambda x: np.nan if dataset['Resv-2'].isnull().all() else x)
    dataset['Resv3_KF'] = dataset['Resv3_KF'].apply(lambda x: np.nan if dataset['Resv-3'].isnull().all() else x)
    dataset['Dist_KF'] = dataset['Dist_KF'].apply(lambda x: np.nan if dataset['Distance'].isnull().all() else x)
    dataset['Vel_KF'] = dataset['Vel_KF'].apply(lambda x: np.nan if dataset['Velocity'].isnull().all() else x)

    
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
    
    dataset['carseg_flag'] = np.sign(dataset['Brake_KF']-0.01) # -1 indicates brake close and 1 indicates brake open    
    dataset['doorseg_flag'] = np.sign(paras['thres_resv3']-dataset['Resv-3']) # series with -1 and 1, -1 indicates door close and 1 indicates door open
    
    carseg_group = dataset[dataset['carseg_flag'] == 1].groupby((dataset['carseg_flag'] != 1).cumsum())
    doorseg_group = dataset[dataset['doorseg_flag'] == 1].groupby((dataset['doorseg_flag'] != 1).cumsum())
    
    for k, v in carseg_group:
        
        CarSeg_list.append(v)  # Car motion cycle list

    for k, v in doorseg_group:
        
        DoorSeg_list.append(v)  # Door motion cycle list


    # 删除第一个不完整的car cycle
    if len(CarSeg_list)>0:
        if CarSeg_list[0].iloc[0]['Brake_KF']>0.5:
    
            del (CarSeg_list[0])
    
    # 删除最后一个不完整的car cycle
            
    if len(CarSeg_list)>0:            
        if CarSeg_list[-1].iloc[-1]['Brake_KF']>0.5:
    
            del (CarSeg_list[-1])
            
    # 删除car segment中小于6s的cycle        
    CarSeg_list = list(filter(lambda x: len(x)>120, CarSeg_list))
    # 删除door segment中为空的cycle        
    DoorSeg_list = list(filter(lambda x: len(x)>0, DoorSeg_list))
    # 删除door segment中首尾segment     
    if len(DoorSeg_list)>0:
     
        if (DoorSeg_list[0].iloc[0]['Time'] == dataset['Time'].iloc[0]) & (DoorSeg_list[0].iloc[-1]['Time'] != dataset['Time'].iloc[-1]):
            del (DoorSeg_list[0])
                 
    if len(DoorSeg_list)>0:
  
        if (DoorSeg_list[-1].iloc[-1]['Time'] == dataset['Time'].iloc[-1]) & (len(DoorSeg_list[-1])<400): # 末尾小于20s的删除
            del (DoorSeg_list[-1])            


    
    # DoorSeg_list = list(filter(lambda x: len(x)>140, DoorSeg_list))
    
    return CarSeg_list, DoorSeg_list


def EgPlot(sequence, deviceID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['Resv-3'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Resv-3')
    lns1 = ax1.plot(sequence['Door'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake')

    lns3 = ax1.plot(sequence['Safety'], linestyle='-', 
                    linewidth=linewidth, color='#9467BD', label='Safety')
                    

    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)\n Velocity (m/s)', color=color)
#    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Resv-1'], linestyle='-',
                    linewidth=linewidth, color='#bbe81a', label='Resv-1')
    
    lns5 = ax2.plot(sequence['Resv-2'], linestyle='-',
                    linewidth=linewidth, color='#FFFFCB', label='Resv-2')
    
    lns6 = ax2.plot(sequence['Motor'], linestyle='-', 
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
#    ax2.set_ylim([0,50])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1+lns2+lns3+lns4+lns5+lns6
    labs = [l.get_label() for l in lns]
    # ax1.legend(lns, labs, bbox_to_anchor=(-0.05, 0.05), loc='upper left',
    #           fancybox=True, framealpha=1,shadow=True, borderpad=1)
    # ax1.legend(lns, labs, ncol=6, loc='upper center')
    # ax1.legend(lns, labs, ncol=4, loc='upper center')

    ax1.legend(lns, labs, bbox_to_anchor=(0.5, 1.14), loc='upper center', fancybox=True, 
               framealpha=1, shadow=True, ncol = 7)
    plt.title(str(sequence.index[0]) +
              '---' + str(sequence.index[-1]), pad=39)
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( deviceID + '-' + '    [ Duration: ' + str(duration) + ' s ]')
    plt.show()
    
def EgPlot_KF(sequence, deviceID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['Resv-3'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Resv-3')
    lns1 = ax1.plot(sequence['Door_KF'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='Door_KF')
    lns2 = ax1.plot(sequence['Brake_KF'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake_KF')

    lns3 = ax1.plot(sequence['Safety_KF'], linestyle='-', 
                    linewidth=linewidth, color='#9467BD', label='Safety_KF')
                    

    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)\n Velocity (m/s)', color=color)
#    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Resv1_KF'], linestyle='-',
                    linewidth=linewidth, color='#bbe81a', label='Resv-1_KF')
    
    lns5 = ax2.plot(sequence['Resv2_KF'], linestyle='-',
                    linewidth=linewidth, color='#FFFFCB', label='Resv-2_KF')
    
    lns6 = ax2.plot(sequence['Motor_KF'], linestyle='-', 
                    linewidth=linewidth, color=color, label='Motor_KF')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
#    ax2.set_ylim([0,50])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1+lns2+lns3+lns4+lns5+lns6
    labs = [l.get_label() for l in lns]
    # ax1.legend(lns, labs, bbox_to_anchor=(-0.05, 0.05), loc='upper left',
    #           fancybox=True, framealpha=1,shadow=True, borderpad=1)
    # ax1.legend(lns, labs, ncol=6, loc='upper center')
    # ax1.legend(lns, labs, ncol=4, loc='upper center')

    ax1.legend(lns, labs, bbox_to_anchor=(0.5, 1.14), loc='upper center', fancybox=True, 
               framealpha=1, shadow=True, ncol = 7)
    plt.title(str(sequence.index[0]) +
              '---' + str(sequence.index[-1]), pad=39)
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( deviceID + '-' + '    [ Duration: ' + str(duration) + ' s ]')
    plt.show()
    
def EgPlot_RawVSKF(seq1,seq2, deviceID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(seq1, linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label=seq1.name)
    lns1 = ax1.plot(seq2, linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label=seq2.name)

                    

    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Current (A)\n Velocity (m/s)', color=color)
#    ax1.set_ylim([0,2.0])

#    ax2.set_ylim([0,50])
    
    
    # fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1
    labs = [l.get_label() for l in lns]
    # ax1.legend(lns, labs, bbox_to_anchor=(-0.05, 0.05), loc='upper left',
    #           fancybox=True, framealpha=1,shadow=True, borderpad=1)
    # ax1.legend(lns, labs, ncol=6, loc='upper center')
    # ax1.legend(lns, labs, ncol=4, loc='upper center')

    ax1.legend(lns, labs, bbox_to_anchor=(0.5, 1.14), loc='upper center', fancybox=True, 
               framealpha=1, shadow=True, ncol = 7)
    plt.title(str(seq1.index[0]) +
              '---' + str(seq1.index[-1]), pad=39)
    duration = (seq1.index[-1] - seq1.index[0]).total_seconds()
    ax1.set_xlabel( deviceID + '-' + '    [ Duration: ' + str(duration) + ' s ]')
    plt.show()
    
    
def ArupPlot(sequence, deviceID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['Resv-3'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Resv-3')
    lns1 = ax1.plot(sequence['Door'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake')

    lns3 = ax1.plot(sequence['Safety'], linestyle='-', 
                    linewidth=linewidth, color='#9467BD', label='Safety')
                    

    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)\n Velocity (m/s)', color=color)
#    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'

    
    lns4 = ax2.plot(sequence['Motor'], linestyle='-', 
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
#    ax2.set_ylim([0,50])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1+lns2+lns3+lns4
    labs = [l.get_label() for l in lns]
    # ax1.legend(lns, labs, bbox_to_anchor=(-0.05, 0.05), loc='upper left',
    #           fancybox=True, framealpha=1,shadow=True, borderpad=1)
    # ax1.legend(lns, labs, ncol=6, loc='upper center')
    # ax1.legend(lns, labs, ncol=4, loc='upper center')

    ax1.legend(lns, labs, bbox_to_anchor=(0.5, 1.14), loc='upper center', fancybox=True, 
               framealpha=1, shadow=True, ncol = 5)
    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]), pad=39)
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( deviceID + '-' + '    [ Duration: ' + str(duration) + ' s ]')
    plt.show()
    
def PlotTwoBrake(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['Resv-3'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Resv-3')
    lns1 = ax1.plot(sequence['Door'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake')

    lns3 = ax1.plot(sequence['Safety'], linestyle='-', 
                    linewidth=linewidth, color='#9467BD', label='Safety')
                    

    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)
#    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Motor'], linestyle='-', 
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
#    ax2.set_ylim([0,50])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1+lns2+lns3+lns4
    labs = [l.get_label() for l in lns]
#    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
#               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    ax1.legend(lns, labs, ncol=5, loc='upper center')

    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( fileID + '-' + '#'+ str(segID) + '    [ Duration: ' + str(duration) + ' s ]')
    
    
def EgPlot_FFT(sequence, deviceID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['Resv-3'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Resv-3')
    lns1 = ax1.plot(sequence['Door'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake')

    lns3 = ax1.plot(sequence['Safety'], linestyle='-', 
                    linewidth=linewidth, color='#9f7e2c', label='Safety')
                    

    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)\n Velocity (m/s)', color=color)
#    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Resv-1'], linestyle='-',
                    linewidth=linewidth, color='#bbe81a', label='Resv-1')
    
    lns5 = ax2.plot(sequence['Resv-2'], linestyle='-',
                    linewidth=linewidth, color='#FFFFCB', label='Resv-2')
    
    lns6 = ax2.plot(sequence['Motor'], linestyle='-', 
                    linewidth=linewidth, color=color, label='Motor')
    
    lns7 = ax2.plot(sequence['FFT-Motor Freq'], linestyle='-', 
                    linewidth=linewidth, color='#9467BD', label='FFT-Motor Freq')



    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)/Frequency (Hz)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
#    ax2.set_ylim([0,50])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1+lns2+lns3+lns4+lns5+lns6+lns7
    labs = [l.get_label() for l in lns]
    # ax1.legend(lns, labs, bbox_to_anchor=(-0.05, 0.05), loc='upper left',
    #           fancybox=True, framealpha=1,shadow=True, borderpad=1)
    # ax1.legend(lns, labs, ncol=6, loc='upper center')
    # ax1.legend(lns, labs, ncol=4, loc='upper center')

    ax1.legend(lns, labs, bbox_to_anchor=(0.5, 1.14), loc='upper center', fancybox=True, 
               framealpha=1, shadow=True, ncol = 4)
    plt.title(str(sequence.index[0]) +
              '---' + str(sequence.index[-1]), pad=39)
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( deviceID + '-' + '    [ Duration: ' + str(duration) + ' s ]')
    plt.show()
    
    
    

def FFTMag_plot(sequence, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['FFT-Motor Mag'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='FFT-Motor Mag')
    lns1 = ax1.plot(sequence['FFT-Resv1 Mag'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='FFT-Resv1 Mag')
    lns2 = ax1.plot(sequence['FFT-Resv2 Mag'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='FFT-Resv2 Mag')

    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('FFT Magnitude (A)', color=color)
#    ax1.set_ylim([0,2.0])

    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1+lns2
    labs = [l.get_label() for l in lns]
#    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
#               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    # ax1.legend(lns, labs, ncol=6, loc='upper center')
    ax1.legend(lns, labs, bbox_to_anchor=(0.5, 1.14), loc='upper center', fancybox=True, framealpha=1, shadow=True, ncol=3)
    plt.title('FFT:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]),pad=39)
    ax1.set_xlabel('Time')
    plt.show()


def FFTFreq_plot(sequence, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['FFT-Motor Freq'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='FFT-Motor Mag')
    lns1 = ax1.plot(sequence['FFT-Resv1 Freq'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='FFT-Resv1 Mag')
    lns2 = ax1.plot(sequence['FFT-Resv2 Freq'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='FFT-Resv2 Mag')

    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('FFT Frequency (Hz)', color=color)
#    ax1.set_ylim([0,2.0])

    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1+lns2
    labs = [l.get_label() for l in lns]
#    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
#               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    # ax1.legend(lns, labs, ncol=6, loc='upper center')
    ax1.legend(lns, labs, bbox_to_anchor=(0.5, 1.14), loc='upper center', fancybox=True, framealpha=1, shadow=True, ncol=3)
    plt.title('FFT:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]),pad=39)
    ax1.set_xlabel('Time')
    plt.show()

def FFTFreqMag_plot(sequence, fig_L, fig_W, fontsize, linewidth):
   
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['FFT-Motor Freq'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='FFT-Motor Freq')

    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Frequency (Hz)', color=color)
#    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns1 = ax2.plot(sequence['FFT-Motor Mag'], linestyle='-', 
                    linewidth=linewidth, color=color, label='FFT-Motor Mag')
    ax2.grid(False)
    ax2.set_ylabel('FFT Magnitude (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
#    ax2.set_ylim([0,50])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1
    labs = [l.get_label() for l in lns]
#    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
#               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    ax1.legend(lns, labs, ncol=2, loc='upper center')

    plt.title('FFT:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]),pad=39)
    ax1.set_xlabel('Time')
    plt.show()

def velocity_cal(dataset):
    dataset['vel'] = dataset['Distance'].diff(periods=20)  # calculate the  velocity
    dataset = dataset.interpolate().fillna(method='bfill') # 用插值法补全缺失数据  
    return dataset    

def LPF(dataset,k):
    i = 0
    dataset['vel_filter'] = dataset['vel'][0]
    N = len(dataset['vel'])
    while i < (N-1):
        dataset['vel_filter'][i+1] = k*dataset['vel'][i+1] + (1-k)*dataset['vel_filter'][i] 
        
        i = i+1
        
    return dataset    
    