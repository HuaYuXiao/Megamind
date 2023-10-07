# -*- coding: utf-8 -*-
"""
Created on Fri Oct  7 17:04:16 2022

@author: SJ CHAI
"""

import MySqlUtil
import MongoUtil
import RedisUtil

from datetime import datetime,timedelta

import pandas as pd
import importlib
import numpy as np

import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
#%% 定义。。

meansObj={ 'dlcgq':['962712300012','962712300013','962712300014','962712300015','962712300016','962712300017',
                    '962712300018','962712300022','962712300021','962712300025','962712300024','962712300028','962712300027'],
             'jlcgq':['962712300019']}
TITLES=['Time','Motor','Brake','Safety','Door','Resv-1','Resv-2','Resv-3','FFT-Motor Freq',
        'FFT-Motor Mag','FFT-Resv1 Freq','FFT-Resv1 Mag','FFT-Resv2 Freq','FFT-Resv2 Mag','Distance']

def getPoints(stationId,devId,devType,means):
    meanSql=""
    for index in range(len(means)):
        if index==0:
            meanSql+=means[index]
        else :
            meanSql+=","+means[index]
    sql="SELECT p.C0110_POINT_ID,p.C0110_FARM_TERM_NO FROM sys_m_point p,sys_m_device d WHERE p.C0003_DEVID=d.C0003_DEVID and p.C0002_STATION_NO="+'%d'%stationId+" and d.c0003_parent_id="+devId+" and d.C0003_DEVTYPE='"+devType+"' and p.C0029_MEASTYPEID in ("+meanSql+") order by p.sort"
    #print(sql)
    return  MySqlUtil.getData(sql)

#获取时间点列表
def getTimes(dateStr,num):
    times=[]
    for i in range(65 * num, 5, -1):
        tempTime = dateStr + timedelta(seconds=-i)
        tempTimeStr = tempTime.strftime("%Y%m%d%H%M%S")
        for j in range(0,1000,50):
            millisecond='%03d'%j
            times.append(tempTimeStr+millisecond)
    return times


def Load_Build_DataFrame(dateStr, paras, Lift_ID): # 从数据库抓取和组装数据
    
    if dateStr=='' or len(dateStr)==0:
        nowTime = datetime.now()
    else:
        nowTime= datetime.strptime(dateStr,'%Y-%m-%d %H:%M:%S')
    times=getTimes(nowTime,1)
    #获取电梯设备列表
    #
    # sql="SELECT d.`C0003_DEVID`,d.`C0003_DEVNAME`,d.`C0002_STATION_NO`,d.`C0002_STATION_NAME`,d.`c0003_field31`  FROM sys_m_device d WHERE c0003_devtype='dt' and c0003_field31 is not null  AND clean_flag IS NOT NULL AND clean_flag!=4 "
    # sql="SELECT d.`C0003_DEVID`,d.`C0003_DEVNAME`,d.`C0002_STATION_NO`,d.`C0002_STATION_NAME`,d.`c0003_field31`  FROM sys_m_device d WHERE c0003_devtype='dt' and c0003_field31 is not null and C0003_DEVID=541434160882"
    sql="SELECT d.`C0003_DEVID`,d.`C0003_DEVNAME`,d.`C0002_STATION_NO`,d.`C0002_STATION_NAME`,d.`c0003_field31`  FROM sys_m_device d WHERE c0003_devtype='dt' and c0003_field31 is not null and C0003_DEVID=" + str(Lift_ID)
    
    datas = MySqlUtil.getData(sql)
    #meansObj = json.loads(MEANS_JSON)
    #处理单个电梯设备
    MongoUtil.MongodbModule.Init()
    RedisUtil.RedisUtil.Init()
    
    threads = []
    for data in datas :
        if (data[4] is  None or len(data[4]) == 0):
            continue
    
        #print('thread')
        # thread=threading.Thread(target=devThread,args=(data,times,nowTime))
        # thread.start()
        # threads.append(thread)
        
    
        
    collName = "data_" + nowTime.strftime("%Y%m")
    
    points = []
    frameData = {}
    timeStrs = []
    for time in times:
        timeStrs.append(
            time[0:4] + "-" + time[4:6] + "-" + time[6:8] + " " + time[8:10] + ":" + time[10:12] + ":" + time[
                                                                                                         12:14] + ":" + time[
                                                                                                                        14:])
    frameData['Time'] = timeStrs
    for devtype in meansObj.keys():
        means = meansObj[devtype]
        # 获取电梯设备的电流传感器、距离传感器设备的测点
        tempPoints = getPoints(data[2], data[0], devtype, means)
        for point in tempPoints:
            points.append(point[0])
    # 从mongodb中获取数据，拼装_id进行查询
    for index in range(len(points)):
        point = points[index]
        ids = []
        for time in times:
            ids.append(time + "_" + '%d' % point)
        mondata = MongoUtil.MongodbModule.findData("db_xgdt", collName, ids)
        framKeyData = []
        for time in times:
            if (time not in mondata):
                framKeyData.append(np.nan)
            else:
                framKeyData.append(mondata[time]['value'])
    
        frameData[TITLES[index + 1]] = framKeyData
    # 组装为pandas 数据对象
    df = pd.DataFrame(frameData)
    # print(df)    
    
    return df, data
    
# def Dist_Vel_Filter(df,V_max,a_max,P_min,P_max,T): #康哥提供的算法
    
#     i = 0   
#     while i < len(df):
#         if P_min < df['Distance'][i+1] < P_max:
#             df['Velocity'][i+1] = np.abs(df['Distance'][i+1] - df['Distance'][i])/T
            
#             if df['Velocity'][i+1] < V_max:
                
#                 df['Accelerate'][i+1] = np.abs(2*(df['Distance'][i+1] - df['Distance'][i]-df['Velocity'][i]*T)/(T*T))
                
#                 if df['Accelerate'][i+1] < a_max:
#                     df['Velocity'][i+1] = np.abs(df['Distance'][i+1] - df['Distance'][i])/T
#                     df['Distance'][i+1] = df['Distance'][i] + (df['Velocity'][i]+df['Velocity'][i+1])*T/2
                
#                 else:
#                     df['Velocity'][i+1] = df['Velocity'][i] + a_max*T
                
#             else:
#                 df['Velocity'][i+1] = df['Velocity'][i]
                
            
#         else: 
#             df['Velocity'][i+1]=0 
                
    
#     return df


# CHAI's method
def DistVel_FilterA(df,V_max,a_max):
    
    df['Dist_A']=df['Distance'].copy() # Dist_A 为距离信号滤波后的序列
    df['Vel_A']=df['Velocity'].copy() # Vel_A 为速度信号滤波后的序列
    df.loc[df['Velocity'] >= V_max,'Dist_A'] = np.nan # 找出速度序列里大于Vmax的位置，并给同样位置的距离赋值nan
    df.loc[df['Velocity'] >= V_max,'Vel_A'] = np.nan # 找出速度序列里大于Vmax的位置，并给同样位置的速度赋值nan
    df = df.interpolate().fillna(method='bfill') # 用插值法补全缺失数据nan  

    df['Acc_A'] = np.abs(df['Vel_A'].diff(periods=20))  # 计算加速度
    df.loc[df['Acc_A'] >= a_max,'Vel_A'] = np.nan # 找出速度序列里大于a_max的位置，并给同样位置的速度赋值nan
    df = df.interpolate().fillna(method='bfill') # 用插值法补全缺失数据nan  

    df['DistA_diff'] = np.abs(df['Dist_A'].diff()) # 计算相邻距离差值
    df.loc[df['DistA_diff'] >= 0.5,'Dist_A'] = np.nan # 找出距离差值序列里大于0.5的位置，并给同样位置的距离赋值nan
    df = df.interpolate().fillna(method='bfill') # 用插值法补全缺失数据nan 

    df['Dist_A'] = df['Dist_A'].resample('1s').median() # 上采样1s的中值
    df['Vel_A'] = df['Vel_A'].resample('1s').median() # 上采样1s的中值
    df = df.interpolate().fillna(method='bfill') # 用插值法补全缺失数据nan 
    return df


# Kang's method
def DistVel_FilterB(df,delta_t,a_max): # 至少取当前时刻前2s的数
    
    # delta_t = 0.5
    # a_max = 3.3
    N = len(df['Distance'])
    i = 21
    flag = 0
    k = 0
    Index_start=[]
    Index_end=[]
    df['Dist_B'] = df['Distance'].copy()
    df['Vel_raw'] = df['Distance'].copy()
    df['Vel_B'] = df['Distance'].copy()
    df['Acc_B'] = df['Distance'].copy()
    #% find the distance spike region according to the limitation of acceleration and velocity
    while i < N:
        vel = df['Dist_B'][i] - df['Dist_B'][i-20] 
        dPcal = df['Dist_B'][i] - df['Dist_B'][i-10]
        dP_max = vel*delta_t + 0.5*a_max*delta_t*delta_t 
        dP_min = vel*delta_t - 0.5*a_max*delta_t*delta_t 
        
        if not dP_min < dPcal < dP_max:
            vel = df['Dist_B'][i-1] - df['Dist_B'][i-21] 
            df['Dist_B'][i]=df['Dist_B'][i-1]+vel*delta_t*0.1
            
            if flag == 0:
                k  += 1
                
                # dataset['Index_start'][k] = i
                Index_start.append(i)
                flag = 1   
            
        else:
            if flag == 1:
            
                
                # dataset['Index_end'][k] = i
                Index_end.append(i)

                flag = 0  
                k  += 1

        
        i = i+1
                        
    #% distance interpolation        
    if len(Index_start)>0:
        for i,v in enumerate(Index_start):
            df['Dist_B'].iloc[(Index_start[i]-10):(Index_end[i]+10)]=np.nan        
            #dataset.loc['Distance',(index_start-1):(index_end+1)] = np.nan
    df['Dist_B'] = df['Dist_B'].interpolate()
    
    #% velocity calculation
    i = 20
    while i < N:
        df['Vel_raw'][i] = df['Distance'][i] - df['Distance'][i-20] 
        df['Vel_B'][i] = df['Dist_B'][i] - df['Dist_B'][i-20] 
        i = i+1
    
    i = 0    
    while i < 20:
        df['Vel_raw'][i] = df['Vel_raw'][20] 
        df['Vel_B'][i] = df['Vel_B'][20] 
        i = i+1
    
    #% acceleration calculation
    i = 20
    while i < N:
        df['Acc_B'][i] = df['Vel_B'][i] - df['Vel_B'][i-20] 
        i = i+1
        
    i = 0    
    while i < 20:
        df['Acc_B'][i] = df['Acc_B'][20]
        i = i+1
        
    # return dataset,Index_start,Index_end
    return df
 
 

def EgPlot(sequence, deviceID, fig_L, fig_W, fontsize, linewidth): # 画图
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
                    
    lns4 = ax1.plot(sequence['Vel_KF'], linestyle='--', 
                    linewidth=linewidth, color='#0d0d0d', label='Velocity')
    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)\n Velocity (m/s)', color=color)
#    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns5 = ax2.plot(sequence['Resv-1'], linestyle='-',
                    linewidth=linewidth, color='#bbe81a', label='Resv-1')
    
    lns6 = ax2.plot(sequence['Resv-2'], linestyle='-',
                    linewidth=linewidth, color='#FFFFCB', label='Resv-2')
    
    lns7 = ax2.plot(sequence['Motor'], linestyle='-', 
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
    lns = lns0+lns1+lns2+lns3+lns4+lns5+lns6+lns7
    labs = [l.get_label() for l in lns]
    # ax1.legend(lns, labs, bbox_to_anchor=(-0.05, 0.05), loc='upper left',
    #           fancybox=True, framealpha=1,shadow=True, borderpad=1)
    # ax1.legend(lns, labs, ncol=6, loc='upper center')
    # ax1.legend(lns, labs, ncol=4, loc='upper center')

    ax1.legend(lns, labs, bbox_to_anchor=(0.5, 1.14), loc='upper center', fancybox=True, 
               framealpha=1, shadow=True, ncol = 2)
    plt.title(str(sequence.index[0]) +
              '---' + str(sequence.index[-1]), pad=39)
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( deviceID + '-' + '    [ Duration: ' + str(duration) + ' s ]')
    plt.show()
    
def EgPlot_Distance(sequence, deviceID, fig_L, fig_W, fontsize, linewidth): # 画图
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize) 

    # #############################   图1   ###################################  
    # fig, ax1 = plt.subplot(3,1,1)
    # fig, axs = plt.subplots(2)
    # fig, ((ax1, ax2), (ax3, ax4), (ax5, ax6)) = plt.subplots(3,1)
    fig, (ax1, ax3) = plt.subplots(2,1)
    
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['Distance'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Distance')

    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Distance (m)', color=color)
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns1 = ax2.plot(sequence['Velocity'], linestyle='-',
                    linewidth=linewidth, color=color, label='Velocity')
    
    ax2.grid(False)
    ax2.set_ylabel('Velocity', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1
    labs = [l.get_label() for l in lns]

    ax1.legend(lns, labs, loc='upper center', fancybox=True, 
               framealpha=1, shadow=True, ncol = 2)
    plt.title(str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( deviceID + '-' + '    [ Duration: ' + str(duration) + ' s ]')
    # plt.show()
    
    # #############################   图2   ###################################  
    # fig, ax3 = plt.subplot(3,1,2)
    color = 'tab:blue'
    lns2 = ax3.plot(sequence['Dist_A'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Dist_A')

    ax3.tick_params(axis='y', labelcolor=color)
    ax3.set_ylabel('Distance (m)', color=color)
    
    ax4 = ax3.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns3 = ax4.plot(sequence['Vel_A'], linestyle='-',
                    linewidth=linewidth, color=color, label='Vel_A')
    
    ax4.grid(False)
    ax4.set_ylabel('Velocity', color=color)  # we already handled the x-label with ax1
    ax4.tick_params(axis='y', labelcolor=color)
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax4.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns2+lns3
    labs = [l.get_label() for l in lns]

    ax3.legend(lns, labs, loc='upper center', fancybox=True, 
               framealpha=1, shadow=True, ncol = 2)
    plt.title('Filter A')
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax3.set_xlabel( deviceID + '-' + '    [ Duration: ' + str(duration) + ' s ]')
    # plt.show()    
    
    plt.show()      
    
    
# 对比滤波效果
def EgPlot_Comparison(sequence, deviceID, fig_L, fig_W, fontsize, linewidth): # 画图
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize) 

    # #############################   图1   ###################################  
    # fig, ax1 = plt.subplot(3,1,1)
    # fig, axs = plt.subplots(2)
    # fig, ((ax1, ax2), (ax3, ax4), (ax5, ax6)) = plt.subplots(3,1)
    fig, (ax1, ax3, ax5) = plt.subplots(3,1)
    
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['Distance'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Distance')

    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Distance (m)', color=color)
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns1 = ax2.plot(sequence['Velocity'], linestyle='-',
                    linewidth=linewidth, color=color, label='Velocity')
    
    ax2.grid(False)
    ax2.set_ylabel('Velocity', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1
    labs = [l.get_label() for l in lns]

    ax1.legend(lns, labs, loc='upper center', fancybox=True, 
               framealpha=1, shadow=True, ncol = 2)
    plt.title(str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( deviceID + '-' + '    [ Duration: ' + str(duration) + ' s ]')
    # plt.show()
    
    # #############################   图2   ###################################  
    # fig, ax3 = plt.subplot(3,1,2)
    color = 'tab:blue'
    lns2 = ax3.plot(sequence['Dist_A'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Dist_A')

    ax3.tick_params(axis='y', labelcolor=color)
    ax3.set_ylabel('Distance (m)', color=color)
    
    ax4 = ax3.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns3 = ax4.plot(sequence['Vel_A'], linestyle='-',
                    linewidth=linewidth, color=color, label='Vel_A')
    
    ax4.grid(False)
    ax4.set_ylabel('Velocity', color=color)  # we already handled the x-label with ax1
    ax4.tick_params(axis='y', labelcolor=color)
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax4.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns2+lns3
    labs = [l.get_label() for l in lns]

    ax3.legend(lns, labs, loc='upper center', fancybox=True, 
               framealpha=1, shadow=True, ncol = 2)
    plt.title('Filter A')
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax3.set_xlabel( deviceID + '-' + '    [ Duration: ' + str(duration) + ' s ]')
    # plt.show()    
    
    # #############################   图3   ###################################  
    # fig, ax5 = plt.subplot(3,1,3)
    color = 'tab:blue'
    lns4 = ax5.plot(sequence['Dist_B'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Dist_B')

    ax5.tick_params(axis='y', labelcolor=color)
    ax5.set_ylabel('Distance (m)', color=color)
    
    ax6 = ax5.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns5 = ax6.plot(sequence['Vel_B'], linestyle='-',
                    linewidth=linewidth, color=color, label='Vel_B')
    
    ax6.grid(False)
    ax6.set_ylabel('Velocity', color=color)  # we already handled the x-label with ax1
    ax6.tick_params(axis='y', labelcolor=color)
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax6.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns4+lns5
    labs = [l.get_label() for l in lns]

    ax5.legend(lns, labs, loc='upper center', fancybox=True, 
               framealpha=1, shadow=True, ncol = 2)
    plt.title('Filter B')
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax5.set_xlabel( deviceID + '-' + '    [ Duration: ' + str(duration) + ' s ]')
    plt.show()      
    
    
    
    
    
    
    
    
    
    
    
    