import os
import numpy as np
import pandas as pd


# 2023-02-03

def is_nan(seq, time_start, time_end, component_name):
    # print(seq.head())
    seq['Time'] = pd.to_datetime(seq['Time'], errors='coerce', format='%Y-%m-%d %H:%M:%S:%f')
    seq.reset_index()
    seq = seq.set_index('Time')
    # seq = seq.loc['2023-03-31 19:28:53':'2023-03-31 19:28:58']
    seq = seq.loc[time_start:time_end]
    print(len(seq[component_name]))
    print(seq[component_name])
    # seq['Resv-1']
    seq = np.reshape(np.array(seq[component_name]), (1, -1))
    # print(seq)
    seq = seq.squeeze(-2)
    count = 0
    for i in seq:
        if i == 'NAN':
            count += 1
        if count > 5:
            print(True)
