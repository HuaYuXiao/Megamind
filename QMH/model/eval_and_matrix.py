import os
import pandas as pd
import numpy as np
import warnings
import torch
import torch.nn as nn
from torch.utils import data
from tqdm import tqdm


def get_abbomal(month):
    if month == '202209':
        abnormal_list = [1649, 1821, 16929, 38564]
    elif month == '202210':
        abnormal_list = [1904, 2890, 2914, 11403, 17404, 24275, 31492, 45380]
    elif month == '202211':
        abnormal_list = [37900, 38403, 39496]
    elif month == '202212':
        abnormal_list = [3730, 7266, 17419, 25232, 28126, 37932, 38836, 42713, 42714, 42890, 42985, 42997, 43262, 43319, 44363, 45206, 45218]
    elif month == '202301':
        abnormal_list = [210, 4532, 6181, 6629, 6699, 6850, 9762, 11912, 12355, 23498, 25803, 27315, 29836, 30195, 33640, 35332, 38573, 44994, 45119, 47610, 51451, 51536, 53841]
    elif month == '202302':
        abnormal_list = [756, 1319, 1616, 2842, 2843, 3108, 3113, 3153, 3183, 3184, 3206, 3207, 3216, 3220, 3226, 3228, 4759, 5220, 6201, 6216, 6428, 8710, 9084, 11322, 13619, 17634, 18781, 20081, 21303, 21328, 22736, 25655, 26202, 27311, 28233, 28326, 29686, 30888, 31434, 31591, 31770, 32074, 32354, 33552, 35562, 35911, 36507, 36677, 36847, 37716, 38018, 38071, 38077, 38410, 38552, 40646, 40934, 41650, 41771, 41797, 43282, 43284, 46218, 46261, 46262, 46453, 47105, 47801, 48713, 49212]
    elif month == '202303':
        abnormal_list = [38, 39, 41, 286, 468, 502, 665, 716, 749, 812, 905, 906, 1020, 1021, 1031, 1069, 1129, 1137, 1191, 1524, 1525, 1625, 1757, 1759, 1801, 2080, 2215, 2235, 2465, 2525, 2589, 2595, 2617, 2646, 2659, 2729, 2753, 2755, 2783, 2832, 2876, 2925, 2960, 3158, 3225, 3825, 3944, 5151, 14074, 14996, 16796, 17343, 17456, 17457, 17516, 17529, 17593, 17628, 17677, 17832, 17864, 18578, 18630, 18682, 18767, 18768, 19041, 19094, 19095, 19202, 19211, 19216, 19420, 19487, 19587, 19593, 19595, 19631, 22351, 25609, 30346, 30347, 36097, 39712, 41184, 43595]

    return abnormal_list


def get_score(normal, index):
    index = index.values.tolist()
    
    os.chdir(r'E:\QMH\L3\pro_Door\model\v12')
    ai_model = torch.load('model_QMH_L3_door_v12.pt')
    ai_model = ai_model.cuda()
    ai_model.eval()

    test_data = torch.FloatTensor(np.array(normal))
    test_iter = data.DataLoader(test_data, batch_size, shuffle=False, drop_last=True)

    whole_score = []

    k = 0
    for each_data in tqdm(test_iter):
        each_data = each_data.cuda()
        y_pred = ai_model(each_data)
        y_pred = y_pred.squeeze()

        for i in range(batch_size):
            k += 1
            s = criterion(each_data[i], y_pred[i]).cpu().detach().numpy()
            s = float(s)
            s = round(s, 3)

            whole_score.append(s)

    abnormal_index = []

    cnt = 0
    for each_score in whole_score:
        if each_score > abnormal_threshold:
            abnormal_index.append(index[cnt])
        cnt += 1

    abnormal_index = [item for sublist in abnormal_index for item in sublist]

    # 使用 set 来去除重复的值，并将其转换回列表
    abnormal_evaluate = list(set(abnormal_index))

    print(abnormal_evaluate)

    return abnormal_evaluate


def compare(abnormal_actual, abnormal_evaluate):
    # 将列表转换为集合
    set_actual = set(abnormal_actual)
    set_evaluate = set(abnormal_evaluate)

    # 正确
    common_elements = set_actual.intersection(set_evaluate)
    AF_PF = len(common_elements)

    # 错判
    unique_to_actual = set_actual.difference(set_evaluate)
    AF_PT = len(unique_to_actual)

    # 误判
    unique_to_evaluate = set_actual.difference(set_actual)
    AT_PF = len(unique_to_evaluate)

    return AF_PF, AF_PT, AT_PF


if __name__ == '__main__':
    warnings.filterwarnings('ignore')

    month = ['202209', '202210', '202211', '202212', '202301', '202302', '202303']

    abnormal_threshold = 5

    batch_size = 1024
    criterion = nn.MSELoss(reduction='sum').cuda()

    for each_month in month:
        print('processing: ', each_month)

        abnormal_actual = get_abbomal(each_month)

        os.chdir(r'E:\QMH\L3\pro_Door\data\normal')
        normal_name = f'normal_QMH_L3_Door_{each_month}.csv'
        normal = pd.read_csv(normal_name)

        os.chdir(r'E:\QMH\L3\pro_Door\data\index')
        index_name = f'index_QMH_L3_Door_{each_month}.csv'
        index = pd.read_csv(index_name)

        abnomal_evaluate = get_score(normal, index)
    
        AF_PF, AF_PT, AT_PF = compare(abnormal_actual, abnomal_evaluate)

