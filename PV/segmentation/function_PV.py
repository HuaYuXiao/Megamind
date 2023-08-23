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


def Data_offlinesegment(df, paras, symbol):
    df = df.iloc[3600*20*0:3600*20*24]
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
        
    # remove the outliers
    df.loc[df['Distance'] >= 100,'Distance'] = np.nan
    df.loc[df['Distance'] == 0,'Distance'] = np.nan

    # calculate the abs velocity
    df['Velocity'] = np.abs(df['Distance'].diff(periods=20))
    
    df.loc[df['Motor'] < 0.15,'Motor'] = 0
    df.loc[df['Brake'] < 0.15,'Brake'] = 0
    df.loc[df['Door'] < 0.025,'Door'] = 0
    df.loc[df['Safety'] < 0,'Safety'] = 0

    # df.loc[df['Resv-1'] < 0.1,'Resv-1'] = 0

    df.loc[df['Resv-2'] < 0.1,'Resv-2'] = 0
    df.loc[df['Resv-3'] < 0,'Resv-3'] = 0
    df.loc[df['Distance'] < 0,'Distance'] = 0
    df.loc[df['Velocity'] < 0,'Velocity'] = 0
    
    CarSeg_list = []
    DoorSeg_list = []
    
    # -1 indicates brake close and 1 indicates brake open
    df['carseg_flag'] = np.sign(df['Brake']-0.01)
   
    if symbol==1:
        test_df = df['Resv-3']
        test_df = test_df.dropna()
        q1 = np.percentile(test_df.values, 25)
        q3 = np.percentile(test_df.values, 75)
        threshold = (q1 + q3) / 2
        print(threshold)
        # threshold = 0.04

        # series with -1 and 1, -1 indicates door close and 1 indicates door open
        df['doorseg_flag'] = np.sign(threshold-df['Resv-3'])
    elif symbol==2:
        # series with -1 and 1, -1 indicates door close and 1 indicates door open
        df['doorseg_flag'] = np.sign(paras['Dooropen_SafetyI_range'][1]-df['Safety'])
    else:
        # -1 indicates brake open and 1 indicates brake close
        df['doorseg_flag'] = np.sign(0.01 - df['Brake']) 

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
        if CarSeg_list[0].iloc[0]['Brake']>0.5:    
            del (CarSeg_list[0])
            
    # 删除最后一个不完整的car cycle     
    if len(CarSeg_list)>0:            
        if CarSeg_list[-1].iloc[-1]['Brake']>0.5:    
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


def PlotOneBrake(sequence, fileID, segID):
    fig_L = 12
    fig_W = 5
    fontsize = 1.5 
    linewidth = 2

    sns.set(rc={'figure.figsize': (fig_L, fig_W)})
    sns.set(font_scale=fontsize)
    fig, ax1 = plt.subplots()
    color = 'tab:blue'

    lns1 = ax1.plot(sequence['Door'], 
                    linestyle='-',
                    linewidth=linewidth, 
                    color='#1F77B4', 
                    label='Door')
    
    lns2 = ax1.plot(sequence['Brake'], 
                    linestyle='-',
                    linewidth=linewidth, 
                    color='#2C9F2C', 
                    label='Brake')
    
    lns3 = ax1.plot(sequence['Safety'], 
                    linestyle='-',
                    linewidth=linewidth, 
                    color='#9467BD', 
                    label='Safety')

    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylim([0, 0.5])
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)

    # instantiate a second axes that shares the same x-axis
    ax2 = ax1.twinx()  
    color = 'tab:red'

    lns4 = ax2.plot(sequence['Motor'], 
                    linestyle='-',
                    linewidth=linewidth, 
                    color=color, 
                    label='Motor')
    
    lns5 = ax2.plot(sequence['Resv-1'], 
                linestyle='-',
                linewidth=linewidth, 
                color='#bbe81a', 
                label='Resv-1')
    
    ax2.grid(False)
    ax2.set_ylabel('Motor/Resv-1 Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
    ax2.set_ylim([0, 10])

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1 + lns2+lns3+lns4+lns5
    labs = [l.get_label() for l in lns]

    ax1.legend(lns, labs, ncol=4, loc='upper center')

    plt.title('Current Signals:' + str(sequence.index[0]) +'---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(fileID + '-' + '#' + str(segID) + ' [Duration:' + str(duration) + 's]')
