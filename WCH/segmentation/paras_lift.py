#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import numpy as np

# 定义全局参数
MissingData_Rate = 0.5
thres_numDoor = 6
# 定义各个电梯的关键参数

paras_WCHEWL1 = {
    "RMU_ID": 17,
    "Lift_Name": 'WCHEWL1',
    "Lift_ID": 14,
    "MissingData_Rate": MissingData_Rate,
    "Locked_SafetyI_range": np.array([0.1, 0.16]),
    "Tripped_SafetyI_range": np.array([0.16, 0.2]),
    "Voltage_Dip_range": np.array([0, 0.1]),
    "Run_SafetyI_range":np.array([50, 51]),
    "Idle_SafetyI_range":np.array([-2, -1]),
    "Dooropen_SafetyI_range":np.array([-2, -1]), 
    "InspectionRun_range": np.array([-2, -1]),
    "InspectionStop_range": np.array([-4, -3]),
    "BrIsteady_Range": np.array([1.0, 1.8]),
    "BrIpeak_Range": np.array([1.0, 3.0]),
    "MotIpeak_Range": np.array([20, 60]),
    "MotIsteady_Range": np.array([np.nan,np.nan]),
    "thres_numDoor": thres_numDoor,
    "line_Door": 0.07,
    "DoorWaveform_type": 2,
    "DoorOpenLong_FLAG": 1, # 判断
    "DrIpeak_Range": np.array([0.08, 0.35]),
    "RatedSpeed": 1.5,        
    "DoorError_max": np.nan,
    "MotorError_max": np.nan,
    "BrakeError_max": np.nan,
    "Floor": np.array([np.nan,36.33,31.16,26.16,20.66,16.14,11.64,7.16,2.09,np.nan,np.nan,np.nan,np.nan,np.nan]),# LG,G,1,2,3,4,5,6,7,8,9,10,11,12
    "thres_resv3":0.005,
    "AI_FLAG": 0,
    "Motor_type": "AC"
    }

paras_WCHEWL2 = {
    "RMU_ID": 18,
    "Lift_Name": 'WCHEWL2',
    "Lift_ID": 15,
    "MissingData_Rate": MissingData_Rate,
    "Locked_SafetyI_range": np.array([0.1, 0.16]),
    "Tripped_SafetyI_range": np.array([0.16, 0.2]),
    "Voltage_Dip_range": np.array([0, 0.1]),
    "Run_SafetyI_range":np.array([50, 51]),
    "Idle_SafetyI_range":np.array([-2, -1]),
    "Dooropen_SafetyI_range":np.array([-2, -1]), 
    "InspectionRun_range": np.array([-2, -1]),
    "InspectionStop_range": np.array([-4, -3]),
    "BrIsteady_Range": np.array([0.5, 1.8]),
    "BrIpeak_Range": np.array([1.0, 3.0]),
    "MotIpeak_Range": np.array([20, 60]),
    "MotIsteady_Range": np.array([np.nan,np.nan]),
    "thres_numDoor": thres_numDoor,
    "line_Door": 0.07,
    "DoorWaveform_type": 2,
    "DoorOpenLong_FLAG": 1, # 判断
    "DrIpeak_Range": np.array([0.08, 0.35]),
    "RatedSpeed": 1.5,        
    "DoorError_max": np.nan,
    "MotorError_max": np.nan,
    "BrakeError_max": np.nan,
    # "Floor": np.array([np.nan,36.33,31.16,26.16,20.66,16.14,11.64,7.16,2.09,np.nan,np.nan,np.nan,np.nan,np.nan]),# LG,G,1,2,3,4,5,6,7,8,9,10,11,12
    "Floor": np.nan,
    "thres_resv3":0.005,
    "AI_FLAG": 0,
    "Motor_type": "AC"
    }

paras_WCHMWL13 = {
    "RMU_ID": 22,
    "Lift_Name": 'WCHMWL13',
    "Lift_ID": 19,
    "MissingData_Rate": MissingData_Rate,
    "Locked_SafetyI_range": np.array([-2,-1]),
    "Tripped_SafetyI_range": np.array([0, 0.01]),
    "Voltage_Dip_range": np.array([-2,-1]),
    "Run_SafetyI_range":np.array([0.28, 0.36]),
    "Idle_SafetyI_range":np.array([0.08, 0.14]),
    "Dooropen_SafetyI_range":np.array([0.02, 0.08]), 
    "InspectionRun_range": np.array([-2, -1]),
    "InspectionStop_range": np.array([-4, -3]),
    "BrIsteady_Range": np.array([0.4, 1.2]),
    "BrIpeak_Range": np.array([0.6, 1.0]),
    "MotIpeak_Range": np.array([0, 80]),
    "MotIsteady_Range": np.array([np.nan,np.nan]),
    "thres_numDoor": np.nan,
    "line_Door": np.nan,
    "DoorWaveform_type": np.nan,
    "DoorOpenLong_FLAG": 1, # 判断
    "DrIpeak_Range": np.array([np.nan, np.nan]),
    "RatedSpeed": 2.5,        
    "DoorError_max": np.nan,
    "MotorError_max": np.nan,
    "BrakeError_max": np.nan,
    "Floor": np.array([np.nan,np.nan,np.nan,np.nan,np.nan,57.38,np.nan,
                   np.nan,np.nan,np.nan,33.22,27.81,23.87,19.83,15.76,
                   11.79,7.80,3.77]),# LG,G,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15
    "thres_resv3":np.nan,
    "AI_FLAG": 0,
    "Motor_type": "AC"
    }

paras_WCHMWL15 = {
    "RMU_ID": 23,
    "Lift_Name": 'WCHMWL15',
    "Lift_ID": 18,
    "MissingData_Rate": MissingData_Rate,
    "Locked_SafetyI_range": np.array([-2,-1]),
    "Tripped_SafetyI_range": np.array([0, 0.01]),
    "Voltage_Dip_range": np.array([-2,-1]),
    "Run_SafetyI_range":np.array([0.22, 0.28]),
    "Idle_SafetyI_range":np.array([0.07, 0.14]),
    "Dooropen_SafetyI_range":np.array([0.02, 0.07]), 
    "InspectionRun_range": np.array([-2, -1]),
    "InspectionStop_range": np.array([-4, -3]),
    "BrIsteady_Range": np.array([0.6, 1.2]),
    "BrIpeak_Range": np.array([1.5, 2.2]),
    "MotIpeak_Range": np.array([0, 80]),
    "MotIsteady_Range": np.array([np.nan,np.nan]),
    "thres_numDoor": np.nan,
    "line_Door": np.nan,
    "DoorWaveform_type": np.nan,
    "DoorOpenLong_FLAG": 1, # 判断
    "DrIpeak_Range": np.array([np.nan, np.nan]),
    "RatedSpeed": 2.5,        
    "DoorError_max": np.nan,
    "MotorError_max": np.nan,
    "BrakeError_max": np.nan,
    "Floor": np.array([np.nan,np.nan,np.nan,np.nan,np.nan,58.28,np.nan,
                       np.nan,np.nan,np.nan,34.13,28.75,24.66,19.98,15.93,
                       12.47,8.22,3.86]),# LG,G,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15
    "thres_resv3":np.nan,
    "AI_FLAG": 0,
    "Motor_type": "AC"
    }

paras_WCHWWL8 = {
    "RMU_ID": 29,
    "Lift_Name": 'WCHWWL8',
    "Lift_ID": 16,
    "MissingData_Rate": MissingData_Rate,
    "Locked_SafetyI_range": np.array([-2, -1]),
    "Tripped_SafetyI_range": np.array([0, 0.12]),
    "Voltage_Dip_range": np.array([-2, -1]),
    "Run_SafetyI_range":np.array([0.21, 0.26]),
    "Idle_SafetyI_range":np.array([-2, -1]),
    "Dooropen_SafetyI_range":np.array([0.16, 0.21]), 
    "InspectionRun_range": np.array([-2, -1]),
    "InspectionStop_range": np.array([-4, -3]),
    "BrIsteady_Range": np.array([0.9, 1.3]),
    "BrIpeak_Range": np.array([0.9, 1.4]),
    "MotIpeak_Range": np.array([0, 60]),
    "MotIsteady_Range": np.array([np.nan,np.nan]),
    "thres_numDoor": thres_numDoor,
    "line_Door": 0.09,
    "DoorWaveform_type": 2,
    "DoorOpenLong_FLAG": 1, # 判断
    "DrIpeak_Range": np.array([np.nan, np.nan]),
    "RatedSpeed": 3.0,        
    "DoorError_max": np.nan,
    "MotorError_max": np.nan,
    "BrakeError_max": np.nan,
    "Floor": np.nan,
    "thres_resv3":np.nan,
    "AI_FLAG": 0,
    "Motor_type": "AC"
    }

paras_WCHWWL9 = {
    "RMU_ID": 30,
    "Lift_Name": 'WCHWWL9',
    "Lift_ID": 17,
    "MissingData_Rate": MissingData_Rate,
    "Locked_SafetyI_range": np.array([-2, -1]),
    "Tripped_SafetyI_range": np.array([0, 0.12]),
    "Voltage_Dip_range": np.array([-2, -1]),
    "Run_SafetyI_range":np.array([0.21, 0.26]),
    "Idle_SafetyI_range":np.array([-2, -1]),
    "Dooropen_SafetyI_range":np.array([0.16, 0.21]), 
    "InspectionRun_range": np.array([-2, -1]),
    "InspectionStop_range": np.array([-4, -3]),
    "BrIsteady_Range": np.array([0.7, 1.1]),
    "BrIpeak_Range": np.array([1.7, 2.5]),
    "MotIpeak_Range": np.array([0, 60]),
    "MotIsteady_Range": np.array([np.nan,np.nan]),
    "thres_numDoor": thres_numDoor,
    "line_Door": 0.18,
    "DoorWaveform_type": 2,
    "DoorOpenLong_FLAG": 1, # 判断
    "DrIpeak_Range": np.array([np.nan, np.nan]),
    "RatedSpeed": 3.0,        
    "DoorError_max": np.nan,
    "MotorError_max": np.nan,
    "BrakeError_max": np.nan,
    "Floor": np.nan,
    "thres_resv3":np.nan,
    "AI_FLAG": 0,
    "Motor_type": "AC"
    }
