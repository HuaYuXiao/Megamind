import os
import random
import pandas as pd
import numpy as np
from sources import SeqPlotSeg
fileID = 'FSD'
os.chdir(r'F:\data\FSD\L1')
doorseg_raw = pd.read_pickle('FSD_L1_Door_202204_py39')
os.chdir(r'F:\Project_Elevator\FSD_Door\pic\202204\error_pic')

# seg_id = random.sample([i for i in range(len(doorseg_raw))],100)
seg_id = [237, 254, 320, 692, 845, 987, 1314, 1714, 1966, 2719, 3030, 3179, 3183, 3620, 3687, 4526, 5620, 6202, 6334, 6404, 6973, 7000, 7196, 7790, 7808, 8028, 8878, 9029, 10108, 10143, 10301, 11233, 11660, 11912, 12194, 12204, 12502, 12511, 12543, 12865, 12960, 12992, 13171, 13216, 13403, 13796, 14339, 14539, 14562, 15230, 15354, 15761, 15800, 16088, 16139, 16268, 17455, 17614, 18380, 19010, 19051, 19214, 19462, 19541, 19640, 19963, 20257, 21297, 22316, 22390, 22394, 22397, 22601, 22760, 22819, 23040, 23386, 23469, 23834, 24069, 24201, 24668, 25305, 25378, 25418, 25501, 25955, 26382, 26482, 26547, 26556, 26960, 26972, 27028, 27315, 27720, 27941, 27953, 28746, 28757, 28776, 29143, 29754, 29853, 31141]

# for segID in range(len(doorseg_raw)):
for segID in seg_id:
    seq = doorseg_raw[segID]
    seq['Time'] = pd.to_datetime(seq['Time'])  # convert to datetime
    seq = seq.set_index('Time')  # set datetime-based index
    SeqPlotSeg.SaveOneBrake_KF(seq, fileID, segID, 12, 5, 1.5, 2)
    # SeqPlotSeg.SaveTwoBrake_KF(seq, fileID, segID, 12, 5, 1.5, 2)
