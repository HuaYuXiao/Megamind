from tqdm import trange
from matplotlib import pyplot as plt
from torch.utils import data
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import os
import torch.optim as optim
import platform

from model import LSTM_AutoEncoder_Door


def check_platform():
    # Get the name of the current operating system
    os_name = platform.system()

    # Check the operating system
    if os_name == "Windows":
        return 0
    elif os_name == "Linux":
        return 1
    elif os_name == "Darwin":
        return 2
    else:
        print("Unknown operating system:", os_name)


if __name__ == '__main__':
    # Set the model hyperparameters
    input_size = 800
    batch_size = 2048
    hidden_size_LSTM = 400
    hidden_size_fc = 200
    epoch = 500
    lr = 0.001
    # Define the loss functions
    criterion = nn.MSELoss().cuda()

    if check_platform() == 0:
        normal_path = r'E:\QMH\L3\pro_Brake\data\normal'
        model_path = r'/Volumes/T7 Shield/QMH/L3/pro_Brake/model/v5'
    elif check_platform() == 2: 
        normal_path = r'/Volumes/T7 Shield/QMH/L3/pro_Brake/data/normal'
        model_path = r'/Volumes/T7 Shield/QMH/L3/pro_Brake/model/v5'

    # Set the current working directory
    os.chdir(normal_path)
    # Read the CSV files
    data1 = pd.read_csv('normal_QMH_L3_Car_202301.csv')
    data2 = pd.read_csv('normal_QMH_L3_Car_202302.csv')
    data3 = pd.read_csv('normal_QMH_L3_Car_202303.csv')
    data4 = pd.read_csv('normal_QMH_L3_Car_202304.csv')
    # Concatenate the data and convert it to PyTorch FloatTensor
    train_data = torch.FloatTensor(np.array(pd.concat([data1, data2, data3, data4], ignore_index=True)))
    # Create data loaders for training and testing
    train_iter = data.DataLoader(train_data, batch_size, shuffle=True, drop_last=True)

    # Create an instance of the LSTM AutoEncoder model
    lstm_ae = LSTM_AutoEncoder_Door(input_size, hidden_size_LSTM, hidden_size_fc, batch_size)
    # Move the model to GPU
    lstm_ae = lstm_ae.cuda()

    optimizer = optim.Adam(lstm_ae.parameters(), lr=lr)

    epoch_loss = []
    losses = []

    lstm_ae.train()
    # Training loop
    for i in trange(epoch):
        for x in train_iter:
            # Move the input data to the GPU
            x = x.cuda()  
            # Forward pass through the model
            y_pred = lstm_ae(x)  
            # Remove unnecessary dimensions from the predictions
            y_pred = y_pred.squeeze()  
            # Clear the gradients of the optimizer
            optimizer.zero_grad()  
            # Compute the loss
            loss = criterion(y_pred, x)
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
    os.chdir(model_path)
    torch.save(lstm_ae, 'model_QMH_L3_brake_v5.pt')
    # Plot the epoch loss
    plt.plot(epoch_loss)
    plt.savefig('loss_QMH_L3_brake_v5.png')
