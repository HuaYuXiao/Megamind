import pandas as pd
import numpy as np
from tsmoothie.smoother import *
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
import datetime
import matplotlib as mpl
import time
import math

mpl.rcParams['agg.path.chunksize'] = 10000

list_raw=['Motor',
          'Brake',
          'Safety',
          'Door',
          'Resv-1',
          'Resv-2',
          'Resv-3',
          'FFT-Motor Freq',
          'FFT-Motor Mag',
          'FFT-Resv1 Freq',
          'FFT-Resv1 Mag',
          'FFT-Resv2 Freq',
          'FFT-Resv2 Mag',
          'Distance']

list_add=['Motor',
          'Brake',
          'Safety',
          'Door',
          'Resv-1',
          'Resv-2',
          'Resv-3',
          'Distance',
          'Velocity']

list_KF=['Motor_KF',
         'Brake_KF',
         'Safety_KF',
         'Door_KF',
         'Resv1_KF',
         'Resv2_KF',
         'Resv3_KF',
         'Dist_KF',
         'Vel_KF']

def Data_offlinesegment(df, paras, symbol):
    df = df.iloc[3600*20*7:3600*20*23]
    df['Time'] = pd.to_datetime(df['Time'],
                                     errors='coerce', 
                                     format='%Y-%m-%d %H:%M:%S:%f')
    
    df.loc[df['Motor'] == 'NAN', 'Motor'] = np.nan
    df['Motor'] = df['Motor'].interpolate()
    df.loc[df['Brake'] == 'NAN', 'Brake'] = np.nan
    df['Brake'] = df['Brake'].interpolate()
    df.loc[df['Door'] == 'NAN', 'Door'] = np.nan
    df['Door'] = df['Door'].interpolate()
    df.loc[df['Motor'] == 'NAN', 'Motor'] = np.nan
    
    # convert object to float
    for i in list_raw:
        df[i]=df[i].astype('float')
    # print(df.dtypes)
    
    # use Kalman Filtering to smooth the data 
    smoother = KalmanSmoother(component='level_trend',component_noise={'level': 0.1, 'trend': 0.1})    
    
    # remove the outliers
    df.loc[df['Distance'] >= 100,'Distance'] = np.nan
    df.loc[df['Distance'] == 0,'Distance'] = np.nan

    # calculate the abs velocity
    df['Velocity'] = np.abs(df['Distance'].diff(periods=20))
    
    df.loc[df['Motor'] < 0.15,'Motor'] = 0
    df.loc[df['Brake'] < 0.2,'Brake'] = 0
    df.loc[df['Door'] < 0.025,'Door'] = 0
    df.loc[df['Safety'] < 0,'Safety'] = 0
    df.loc[df['Resv-1'] < 0.1,'Resv-1'] = 0
    df.loc[df['Resv-2'] < 0.1,'Resv-2'] = 0
    df.loc[df['Resv-3'] < 0,'Resv-3'] = 0
    df.loc[df['Distance'] < 0,'Distance'] = 0
    df.loc[df['Velocity'] < 0,'Velocity'] = 0

    print('KF start......')
    
    time_start = time.time()    
    values = df[list_add]
    # all smoothed sequences, if nan for a whole column, it will be 0
    smooth_seq = smoother.smooth(values.T).smooth_data.T
    df[list_KF] = smooth_seq
    
    time_end = time.time()
    #运行所花时间
    time_c= time_end - time_start
    print('KF finished! time cost:',int(time_c),'s')
    
    df.loc[df['Motor_KF'] < 0,'Motor_KF'] = 0
    df.loc[df['Brake_KF'] < 0.15,'Brake_KF'] = 0
    df.loc[df['Safety_KF'] < 0,'Safety_KF'] = 0
    df.loc[df['Door_KF'] < 0,'Door_KF'] = 0
    df.loc[df['Resv1_KF'] < 0,'Resv1_KF'] = 0
    df.loc[df['Resv2_KF'] < 0,'Resv2_KF'] = 0
    df.loc[df['Resv3_KF'] < 0,'Resv3_KF'] = 0
    df.loc[df['Dist_KF'] < 0,'Dist_KF'] = 0
    df.loc[df['Vel_KF'] < 0.01,'Vel_KF'] = 0
    
    CarSeg_list = []
    DoorSeg_list = []
    
    # -1 indicates brake close and 1 indicates brake open
    df['carseg_flag'] = np.sign(df['Brake_KF']-0.01)
   
    if symbol==1:
        # series with -1 and 1, -1 indicates door close and 1 indicates door open
        df['doorseg_flag'] = np.sign(paras['thres_resv3']-df['Resv-3'])
    elif symbol==2:
        # series with -1 and 1, -1 indicates door close and 1 indicates door open
        df['doorseg_flag'] = np.sign(paras['Dooropen_SafetyI_range'][1]-df['Safety'])
    else:
        # -1 indicates brake open and 1 indicates brake close
        df['doorseg_flag'] = np.sign(0.01 - df['Brake_KF']) 

    carseg_group = df[df['carseg_flag'] == 1].groupby((df['carseg_flag'] != 1).cumsum())
    doorseg_group = df[df['doorseg_flag'] == 1].groupby((df['doorseg_flag'] != 1).cumsum())
    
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
        if (DoorSeg_list[0].iloc[0]['Time'] == df['Time'].iloc[0]) & \
            (DoorSeg_list[0].iloc[-1]['Time'] != df['Time'].iloc[-1]):
            del (DoorSeg_list[0])
                 
    if len(DoorSeg_list)>0:  
        if (DoorSeg_list[-1].iloc[-1]['Time'] == df['Time'].iloc[-1]) & \
            (len(DoorSeg_list[-1])<400): # 末尾小于20s的删除
            del (DoorSeg_list[-1])            
    
    DoorSeg_list = list(filter(lambda x: len(x)>100, DoorSeg_list))
         
    return CarSeg_list, DoorSeg_list


def Plot_car(count,sequence, deviceID, fig_L, fig_W, fontsize, linewidth):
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
    plt.title(str(sequence.index[0]) +'---' + str(sequence.index[-1]), pad=39)
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( deviceID + '-#'+str(count)+'[ Duration:' + str(duration) + 's]')



def Plot_door(count,sequence, deviceID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, axis = plt.subplots()
    color = 'tab:blue'

    lns0 = axis.plot(sequence['Door_KF'],
                    linestyle='-', 
                    linewidth=linewidth,
                    color='#1F77B4',
                    label='Door')
    
    lns1 = axis.plot(sequence['Brake_KF'],
                    linestyle='-',
                    linewidth=linewidth,
                    color='#2C9F2C',
                    label='Brake')
                    
    #axis.grid(False)
    axis.tick_params(axis='y', labelcolor=color)
    axis.set_ylabel('Door/Brake Current (A)', color=color)
        
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays

    # set all labels in one legend
    lns = lns0+lns1
    labs = [l.get_label() for l in lns]

    axis.legend(lns,
               labs,
               bbox_to_anchor=(0.5, 1.14),
               loc='upper center',
               fancybox=True, 
               framealpha=1,
               shadow=True,
               ncol = 7)
    
    plt.title(str(sequence.index[0]) +'---' + str(sequence.index[-1]), pad=39)
    duration = (sequence.index[-1]-sequence.index[0]).total_seconds()
    axis.set_xlabel( deviceID + '-#'+str(count)+'[Duration:' + str(duration) + 's]')
