import os
import pandas as pd
import numpy as np
import warnings
import torch
import torch.nn as nn
from torch.utils import data


def get_fail(month):
    if month == '202209':
        fail_list = []
    elif month == '202210':
        fail_list = [44107, 34521, 26499]
    elif month == '202211':
        fail_list = [21593, 33576]
    elif month == '202212':
        fail_list = [3373, 32562, 32667, 42717, 42797, 42803, 45206, 45248]
    elif month == '202301':
        fail_list = []
    elif month == '202302':
        fail_list = [19894, 19896]
    elif month == '202303':
        fail_list = []

    print(fail_list)

    return fail_list


def get_score(normal, df_index, fail_list):
    df_index = df_index.values.tolist()
    df_index = [item[0] for item in df_index]

    os.chdir(r'E:\QMH\L3\pro_Door\model\v12')
    ai_model = torch.load('model_QMH_L3_door_v12.pt')
    ai_model = ai_model.cuda()
    ai_model.eval()

    test_data = torch.FloatTensor(np.array(normal))
    test_iter = data.DataLoader(test_data, batch_size, shuffle=False, drop_last=True)

    whole_score = []

    k = 0
    for each_data in test_iter:
        each_data = each_data.cuda()
        y_pred = ai_model(each_data)
        y_pred = y_pred.squeeze()

        for i in range(batch_size):
            k += 1
            s = criterion(each_data[i], y_pred[i]).cpu().detach().numpy()
            s = float(s)
            s = round(s, 3)

            whole_score.append(s)

    score_fail = []

    for each_value in fail_list:
        num = df_index.index(each_value)
        score_fail.append(whole_score[num])

    print(score_fail)

    return score_fail


if __name__ == '__main__':
    warnings.filterwarnings('ignore')
    # 设置打印选项，显示整数而不是科学计数法
    pd.set_option('display.float_format', '{:.0f}'.format)

    month = ['202209', '202210', '202211', '202212', '202301', '202302', '202303']
            
    batch_size = 1024
    criterion = nn.MSELoss(reduction='sum').cuda()

    for each_month in month:
        print('processing:', each_month)
        fail_list = get_fail(each_month)

        os.chdir(r'E:\QMH\L3\pro_Door\data\normal')
        normal_name = f'normal_QMH_L3_Door_{each_month}.csv'
        normal = pd.read_csv(normal_name)

        os.chdir(r'E:\QMH\L3\pro_Door\data\index')
        index_name = f'index_QMH_L3_Door_{each_month}.csv'
        df_index = pd.read_csv(index_name)

        score_fail = get_score(normal, df_index, fail_list)

