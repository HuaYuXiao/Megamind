from tqdm import trange
from matplotlib import pyplot as plt
from torch.utils import data
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import os
import torch.optim as optim

from model import LSTM_AutoEncoder_Door

# Set the current working directory
os.chdir(r'E:\QMH\L3\pro_Brake\data\all')

# Read the CSV files
data1 = pd.read_csv('QMH_L3_Car_202302_py39.csv')
data2 = pd.read_csv('QMH_L3_Car_202303_py39.csv')
data3 = pd.read_csv('QMH_L3_Car_202304_py39.csv')
data4 = pd.read_csv('QMH_L3_Car_202305_py39.csv')

# Concatenate the data and convert it to PyTorch FloatTensor
data0 = pd.read_csv('KF_QM_CarSegList_202301.csv')

train_data = torch.FloatTensor(np.array(pd.concat([data1, data2, data3, data4], ignore_index=True)))
test_data = torch.FloatTensor(np.array(data0))

# Set the model hyperparameters
input_size = 800
batch_size = 2048  # 1024  512  256  128
hidden_size_LSTM1 = 600
hidden_size_LSTM2 = 400
hidden_size_LSTM3 = 300
hidden_size_fc1 = 200
hidden_size_fc2 = 100

epoch = 500 # 500
lr = 0.001

# Create an instance of the LSTM AutoEncoder model
lstm_ae = LSTM_AutoEncoder_Door(input_size, hidden_size_LSTM1, hidden_size_LSTM2,
                                      hidden_size_LSTM3, hidden_size_fc1,
                                      hidden_size_fc2, batch_size)

# Move the model to GPU
lstm_ae = lstm_ae.cuda()

# Define the loss functions and optimizer
criterion1 = nn.MSELoss().cuda()
criterion2 = nn.L1Loss().cuda()
optimizer = optim.Adam(lstm_ae.parameters(), lr=lr)

# Create data loaders for training and testing
train_iter = data.DataLoader(train_data, batch_size, shuffle=True, drop_last=True)
test_iter = data.DataLoader(test_data, batch_size, shuffle=False)
# train_iter = data.DataLoader(train_data, 1, shuffle=True, drop_last=True)
# test_iter = data.DataLoader(test_data, 1, shuffle=False)


epoch_loss = []
losses = []
lstm_ae.train()

# Training loop
for i in trange(epoch):
    for x in train_iter:
        x = x.cuda()  # Move the input data to the GPU
        y_pred, encoder1, encoder2 = lstm_ae(x)  # Forward pass through the model
        y_pred = y_pred.squeeze()  # Remove unnecessary dimensions from the predictions
        encoder1 = encoder1.squeeze()  # Remove unnecessary dimensions from the first encoder output
        encoder2 = encoder2.squeeze()  # Remove unnecessary dimensions from the second encoder output
        # Clear the gradients of the optimizer
        optimizer.zero_grad()
        # Reshape target tensor to match the shape of the input tensor
        # target = x.view(-1, 1)
        # Compute the loss
        loss = criterion1(y_pred, x) + 5 * criterion1(encoder1, encoder2)
        # loss = criterion1(y_pred, target) + 5 * criterion1(encoder1, encoder2)
        # Backward pass to compute the gradients
        loss.backward()
        # Store the loss value
        losses.append(loss.cpu().item())
        # Update the model parameters using the gradients
        optimizer.step()

    # Compute the mean loss for the current epoch
    epoch_loss.append(np.mean(losses))
    # Reset the loss list for the next epoch
    losses = []

# Set the current working directory
os.chdir(r'E:\QMH\L3\pro_Motor\model')
# Plot the epoch loss
plt.plot(epoch_loss)
plt.savefig('loss_QMH_L3_motor_202302-202305_v1.png')

torch.save(lstm_ae, 'model_QMH_L3_motor_202302-202305_v1.pt')



# # Set the model in evaluation mode
# lstm_ae.eval()
# # Define the Mean Squared Error loss
# criterion = nn.MSELoss(reduction='sum').cuda()
# # Define the L1 loss
# criterion2 = nn.L1Loss(reduction='sum').cuda()
#
# score = []  # List to store the scores
#
# # Testing loop
# for test_data in test_iter:
#     # Move the test data to the GPU
#     test_data = test_data.cuda()
#     # Perform forward pass through the model
#     y_pred, encoder1, encoder2 = lstm_ae(test_data)
#     # Remove unnecessary dimensions from the first encoder output
#     encoder1 = encoder1.squeeze()
#     # Remove unnecessary dimensions from the second encoder output
#     encoder2 = encoder2.squeeze()
#     # Remove unnecessary dimensions from the predictions
#     y_pred = y_pred.squeeze()
#
#     # print("TEST: ", test_data)  # Print the test data
#     # print("PRED: ", y_pred)  # Print the predictions
#     # print("LOSS: ", criterion(y_pred, test_data))  # Compute and print the loss
#
#     for i in range(batch_size):
#         # Compute the score for each sample by summing the MSE loss and L1 loss
#         score.append(criterion(test_data[i], y_pred[i]).cpu().detach().numpy() +
#                      criterion2(encoder1[i], encoder2[i]).cpu().detach().numpy())
#
#
# # Save the scores to a CSV file
# score = pd.DataFrame(score)
# os.chdir(r"E:\QMH\L3\20230612\QMH_Door\result\202305")
# score.to_csv('score_202305_new.csv', index=False)
