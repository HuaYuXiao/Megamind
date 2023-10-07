from tqdm import trange
from matplotlib import pyplot as plt
from torch.utils import data
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import os
from sources import model

os.chdir(r'F:\Project_Elevator\FSD_Motor\data')
data1 = pd.read_csv('FSD_Motor_KF_202204.csv')
data2 = pd.read_csv('FSD_Motor_KF_202205.csv')
data3 = pd.read_csv('FSD_Motor_KF_202206.csv')
data4 = pd.read_csv('FSD_Motor_KF_202207.csv')
data5 = pd.read_csv('FSD_Motor_KF_202208.csv')
data6 = pd.read_csv('FSD_Motor_KF_202209.csv')

data7 = pd.read_csv('FSD_Motor_KF_202210.csv')
train_data = torch.FloatTensor(np.array(pd.concat([data1, data2, data3, data4, data5, data6], ignore_index=True)))
test_data = torch.FloatTensor(np.array(data7))
# print(train_data.shape)

input_size = 600
hidden_size_LSTM1 = 500
hidden_size_LSTM2 = 400
hidden_size_LSTM3 = 300
batch_size = 2048
hidden_size_fc1 = 200
hidden_size_fc2 = 100
epoch = 2000
lr = 0.001

lstm_ae = model.LSTM_AutoEncoder_Door(input_size, hidden_size_LSTM1, hidden_size_LSTM2,
                                      hidden_size_LSTM3, hidden_size_fc1,
                                      hidden_size_fc2, batch_size)
lstm_ae = lstm_ae.cuda()
criterion1 = nn.MSELoss().cuda()
criterion2 = nn.L1Loss().cuda()
optimizer = torch.optim.Adam(lstm_ae.parameters(), lr=lr)
train_iter = data.DataLoader(train_data, batch_size, shuffle=True, drop_last=True)
test_iter = data.DataLoader(test_data, batch_size, shuffle=False)
epoch_loss = []
losses = []
lstm_ae.train()
for i in trange(epoch):
    for x in train_iter:
        x = x.cuda()
        y_pred, encoder1, encoder2 = lstm_ae(x)
        y_pred = y_pred.squeeze()
        encoder1 = encoder1.squeeze()
        encoder2 = encoder2.squeeze()
        optimizer.zero_grad()
        loss = criterion1(y_pred, x) + 8*criterion1(encoder1, encoder2)
        loss.backward()
        losses.append(loss.cpu().item())
        optimizer.step()
    epoch_loss.append(np.mean(losses))
    losses = []
plt.plot(epoch_loss)
plt.show()

os.chdir(r'F:\Project_Elevator\FSD_Motor\pic\202210')

j = 0
lstm_ae.eval()
criterion = nn.MSELoss(reduction='sum').cuda()
criterion2 = nn.L1Loss(reduction='sum').cuda()

score = []
for test_data in test_iter:
    test_data = test_data.cuda()
    y_pred, encoder1, encoder2 = lstm_ae(test_data)
    encoder1 = encoder1.squeeze()
    encoder2 = encoder2.squeeze()
    y_pred = y_pred.squeeze()

    print("TEST: ", test_data)
    print("PRED: ", y_pred)
    print("LOSS: ", criterion(y_pred, test_data))
    for i in range(batch_size):
        score.append(criterion(test_data[i], y_pred[i]).cpu().detach().numpy() + criterion2(encoder1[i], encoder2[i]).cpu().detach().numpy())

# directoryPath = "D:\huangwenjia\Elevator\data"
# os.chdir(directoryPath)
torch.save(lstm_ae, 'FSD(Motor)_202204-202210_model(202210).pt')
score = pd.DataFrame(score)
score.to_csv('score_202210.csv', index=False)
