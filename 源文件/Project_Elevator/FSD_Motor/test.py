import os
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
import torch
import torch.nn as nn
from torch.utils import data


os.chdir(r'F:\Project_Elevator\FSD_Motor\data')
df = pd.read_csv('FSD_Motor_KF_202210.csv')
os.chdir(r'F:\Project_Elevator\FSD_Motor\pic\202210')
outline_door = torch.load('FSD(Motor)_202204-202210_model(202210).pt')
outline_door = outline_door.cuda()
outline_door.eval()
test_data = torch.FloatTensor(np.array(df))
test_iter = data.DataLoader(test_data, 2048, shuffle=False)
criterion = nn.MSELoss(reduction='sum').cuda()
criterion2 = nn.L1Loss(reduction='sum').cuda()
score = []
k = 0
for test_data in test_iter:
    test_data = test_data.cuda()
    y_pred, encoder1, encoder2 = outline_door(test_data)
    encoder1 = encoder1.squeeze()
    encoder2 = encoder2.squeeze()
    y_pred = y_pred.squeeze()

    print("TEST: ", test_data)
    print("PRED: ", y_pred)
    print("LOSS: ", criterion(y_pred, test_data))

    for i in range(2048):
        k += 1
        s = criterion(test_data[i], y_pred[i]).cpu().detach().numpy() + criterion2(encoder1[i], encoder2[
            i]).cpu().detach().numpy()
        score.append(s)

        # 按顺序画图

        plt.title(s)
        plt.plot(test_data[i].cpu().detach().numpy())
        plt.plot(y_pred[i].cpu().detach().numpy())
        plt.legend(['origin', 'reconstruct'])
        plt.savefig('#' + str(k) + '.jpg')
        plt.close()

        # 画异常图
        # if s > 10:
        #     plt.title(s)
        #     plt.plot(test_data[i].cpu().detach().numpy())
        #     plt.plot(y_pred[i].cpu().detach().numpy())
        #     plt.legend(['origin', 'reconstruct'])
        #     plt.savefig('#'+ str(k) +'.jpg')
        #     plt.close()
