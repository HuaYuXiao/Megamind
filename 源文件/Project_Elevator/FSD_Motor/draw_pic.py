import os
import random
import pandas as pd
import numpy as np
from sources import SeqPlotSeg

fileID = 'FSD'
os.chdir(r'F:\data\FSD\L1')
doorseg_raw = pd.read_pickle('FSD_L1_Car_202210_py39')
# os.chdir(r'F:\Project_Elevator\FSD_Motor\pic\random_pic')
os.chdir(r'F:\Project_Elevator\FSD_Motor\pic\202210\error_pic')

# seg_id = random.sample([i for i in range(len(doorseg_raw))], 100)
seg_id = [7361, 7374, 16679, 16693]

# for segID in range(len(doorseg_raw)):
for segID in seg_id:
    seq = doorseg_raw[segID]
    seq['Time'] = pd.to_datetime(seq['Time'])  # convert to datetime
    seq = seq.set_index('Time')  # set datetime-based index
    SeqPlotSeg.SaveOneBrake_KF(seq, fileID, segID, 12, 5, 1.5, 2)
    # SeqPlotSeg.SaveTwoBrake_KF(seq, fileID, segID, 12, 5, 1.5, 2)
