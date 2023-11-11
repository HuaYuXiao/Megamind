import MySqlUtil
import MongoUtil
import RedisUtil

from datetime import date,datetime,timedelta

import pandas as pd
import importlib
import numpy as np

import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
from scipy.signal import find_peaks
from math import ceil

#%% 定义。。

# meansObj={ 'dlcgq':['962712300012','962712300013','962712300014','962712300015','962712300016','962712300017',
#                     '962712300018','962712300022','962712300021','962712300025','962712300024','962712300028','962712300027'],
#               'jlcgq':['962712300019']}
# TITLES=['Time','Motor','Brake','Safety','Door','Resv-1','Resv-2','Resv-3','FFT-Motor Freq',
#         'FFT-Motor Mag','FFT-Resv1 Freq','FFT-Resv1 Mag','FFT-Resv2 Freq','FFT-Resv2 Mag','Distance']

meansObj={ 'dlcgq':['962712300012','962712300013','962712300014','962712300015','962712300016','962712300017',
                     '962712300018','962712300022','962712300021','962712300025','962712300024','962712300028','962712300027'],
               'jlcgq':['962712300019','962715451075','962715451077']}
TITLES=['Time','Motor','Brake','Safety','Door','Resv-1','Resv-2','Resv-3','FFT-Motor Freq',
        'FFT-Motor Mag','FFT-Resv1 Freq','FFT-Resv1 Mag','FFT-Resv2 Freq','FFT-Resv2 Mag','Distance','floor','velocity']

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


def getTimes_Hourly(dateStr):
    # end_time = datetime.strptime(dateStr,'%Y-%m-%d %H:%M:%S') + timedelta(hours=1)
    end_time = dateStr + timedelta(hours=1)
    times=pd.date_range(start=str(dateStr), end=str(end_time),
                        freq='1s').strftime('%Y-%m-%d %H:%M:%S')

    return times


def getTimes_Daily(dateStr):
    times=pd.date_range(start=str(dateStr) + ' '+'00:00:00', end=str(dateStr) + ' '+'23:59:59',
                        freq='1s').strftime('%Y-%m-%d %H:%M:%S.%f')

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


def Load_Build_DataFrameHourly(dateStr, paras, Lift_ID): # 从数据库抓取和组装数据,一小时数据
    
    if dateStr=='' or len(dateStr)==0:
        nowTime = datetime.now()
    else:
        nowTime= datetime.strptime(dateStr,'%Y-%m-%d %H:%M:%S')
    times=getTimes_Hourly(nowTime)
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
    dataTimes=[]
    for time in times:
        # timeStrs.append(time[0:4] + "-" + time[5:7] + "-" + time[8:10]+ " " + time[11:13]+ ":"+ time[14:16]+ ":" + time[17:19] + ":000")
        timeStrs.append(time)
        temp =time[0:4] + time[5:7] + time[8:10]+ time[11:13]+ time[14:16]+ time[17:19]+"000"
        dataTimes.append(temp)
    
    
    # frameData['Time'] = timeStrs
    # for devtype in meansObj.keys():
    #     means = meansObj[devtype]
    #     # 获取电梯设备的电流传感器、距离传感器设备的测点
    #     tempPoints = getPoints(data[2], data[0], devtype, means)
    #     for point in tempPoints:
    #         points.append(point[0])
    # # 从mongodb中获取数据，拼装_id进行查询
    # for index in range(len(points)):
    #     point = points[index]
    #     ids = []
    #     for time in times:
    #         ids.append(time + "_" + '%d' % point)
    #     mondata = MongoUtil.MongodbModule.findData("db_xgdt", collName, ids)
    #     framKeyData = []
    #     for time in times:
    #         if (time not in mondata):
    #             framKeyData.append(np.nan)
    #         else:
    #             framKeyData.append(mondata[time]['value'])
    
    #     frameData[TITLES[index + 1]] = framKeyData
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
        for time in dataTimes:
            ids.append(time + "_" + '%d' % point)
    
        mondata = MongoUtil.MongodbModule.findData("db_xgdt", collName, ids)
        framKeyData = []
        for time in dataTimes:
            if (time not in mondata):
                framKeyData.append(np.nan)
            else:
                framKeyData.append(mondata[time]['value'])
    
        frameData[TITLES[index + 1]] = framKeyData
    # 组装为pandas 数据对象
    df = pd.DataFrame(frameData)
    # print(df)    
    
    return df, data


def Load_Build_DataFrameDaily(dateStr, paras, Lift_ID): # 从数据库抓取和组装数据
    
    if dateStr=='' or len(dateStr)==0:
        # nowTime = datetime.datetime.now()
        select_day = date.today() - timedelta(1) # 计算时间的前一天
    else:
        # nowTime= datetime.datetime.strptime(dateStr,'%Y-%m-%d %H:%M:%S.%f')
        select_day = datetime.strptime(dateStr,'%Y-%m-%d').date()
    times=getTimes_Daily(select_day)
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
 
