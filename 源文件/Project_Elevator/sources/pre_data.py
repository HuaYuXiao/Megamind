import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler


def pre_data(path_name, file_name, component_name, max_length=1200):
    os.chdir(path_name)
    dataset_raw = pd.read_pickle(file_name)

    whole_Door = []
    index = []
    for i in range(len(dataset_raw)):
        seq = dataset_raw[i]
        seq.loc[seq[component_name] < 0, component_name] = 0
        seq = list(np.reshape(np.array(seq[component_name]), (1, -1)))
        seq_Safety = np.reshape(np.array(dataset_raw[i][component_name]), (-1, 1))
        retain_seq = max_length
        # if max(seq[0]) < 0.1:
        if max(seq[0]) < 0.5:
            continue
        if len(seq_Safety) > retain_seq:
            continue
        whole_Door += seq
        index.append(i)

    whole_Door = pd.DataFrame(whole_Door)
    index = pd.DataFrame(index)
    whole_Door.to_csv(component_name+'_'+file_name+'.csv', index=False)
    index.to_csv('Index_'+component_name+'_'+file_name+'.csv', index=False)
    return whole_Door


def normalization(dataframe, input_size=1200, batch_size=2048, file_name=' '):
    l1 = [0]
    l1 = pd.DataFrame(l1)
    while dataframe.shape[1] < input_size:
        dataframe[dataframe.shape[1] + 1] = l1
    if dataframe.shape[1] > input_size:
        dataframe = dataframe.iloc[:, :input_size]
    count = dataframe.shape[0] % batch_size
    if count != 0:
        count = batch_size - count
    dataframe = np.concatenate([dataframe, np.zeros(shape=(count, input_size))])
    dataframe = np.array(dataframe)
    min_max = MinMaxScaler(feature_range=(0, 1))
    dataframe = min_max.fit_transform(dataframe.T)
    dataframe = dataframe.T
    dataframe = pd.DataFrame(dataframe)
    dataframe.fillna(0, inplace=True)
    dataframe.to_csv(file_name + '.csv', index=False)
