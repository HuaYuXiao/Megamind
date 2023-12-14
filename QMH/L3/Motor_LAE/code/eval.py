import os
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
import torch
import torch.nn as nn
from torch.utils import data


abnormal_threshold = 3

os.chdir(r'E:\QMH\L3\pro_Motor\data\all')
df = pd.read_csv('KF_QM_CarSegList_202301.csv')


os.chdir(r'E:\QMH\L3\pro_Motor\model')
outline_door = torch.load('model_QMH_L3_motor_202302-202305_v1.pt')
outline_door = outline_door.cuda()
outline_door.eval()

test_data = torch.FloatTensor(np.array(df))
test_iter = data.DataLoader(test_data, batch_size=2048, shuffle=False)

criterion = nn.MSELoss(reduction='sum').cuda()
criterion2 = nn.L1Loss(reduction='sum').cuda()


whole_score = []
k = 0
for each_data in test_iter:
    each_data = each_data.cuda()
    y_pred, encoder1, encoder2 = outline_door(each_data)
    encoder1 = encoder1.squeeze()
    encoder2 = encoder2.squeeze()
    y_pred = y_pred.squeeze()

    # print("TEST: ", test_data)
    # print("PRED: ", y_pred)
    # print("LOSS: ", criterion(y_pred, test_data))

    for i in range(2048):
        k += 1
        s = criterion(each_data[i], y_pred[i]).cpu().detach().numpy() \
            + criterion2(encoder1[i], encoder2[i]).cpu().detach().numpy()
        # s = criterion2(encoder1[i], encoder2[i]).cpu().detach().numpy()
        whole_score.append(s)

        # 按顺序画图
        # plt.title(s)
        # plt.plot(each_data[i].cpu().detach().numpy())
        # plt.plot(y_pred[i].cpu().detach().numpy())
        # plt.legend(['origin', 'reconstruct'])
        # plt.savefig('#' + str(k) + '.jpg')
        # plt.close()

        # 画异常图
        if s > abnormal_threshold:
            plt.figure(figsize=(12, 5))  # 设置图像大小为12x5英寸

            plt.plot(each_data[i].cpu().detach().numpy())
            plt.plot(y_pred[i].cpu().detach().numpy())

            plt.title('brake')
            plt.legend(['origin', 'reconstruct'])
            plt.xlabel(s)

            os.chdir(r'E:\QMH\L3\202301\problem_motor')
            plt.savefig('#'+ str(k) +'.jpg')
            plt.close()


index = []
score = []

cnt = 0
for each_score in whole_score:
    if each_score > abnormal_threshold:
        index.append(cnt)
        score.append(each_score)
    cnt += 1

print(len(index))
print(index)
print(score)