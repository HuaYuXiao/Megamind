from tqdm import trange
from matplotlib import pyplot as plt
from torch.utils import data
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import os
import torch.optim as optim

from model import ai_model


if __name__ == '__main__':
    # Set the model hyperparameters
    input_size = 400
    lstm_size = 200    
    fc_size = 100  
    batch_size = 1024
    epoch = 100
    lr = 0.001
    # Define the loss functions
    criterion = nn.MSELoss().cuda()

    normal_path = r'E:\QMH\L3\pro_door_new\data\normal'
    model_path = r'E:\QMH\L3\pro_door_new\model\v11'

    # Set the current working directory
    os.chdir(normal_path)
    # Read the CSV files
    data1 = pd.read_csv('normal_QMH_L3_Door_202304.csv')
    data2 = pd.read_csv('normal_QMH_L3_Door_202305.csv')
    data3 = pd.read_csv('normal_QMH_L3_Door_202306.csv')
    # Concatenate the data and convert it to PyTorch FloatTensor
    train_data = torch.FloatTensor(np.array(pd.concat([data1, data2, data3], ignore_index=True)))
    # Create data loaders for training and testing
    train_iter = data.DataLoader(train_data, batch_size, shuffle=True, drop_last=True)

    # Create an instance of the LSTM AutoEncoder model
    ai_model = ai_model(input_size, lstm_size, fc_size, batch_size)
    # Move the model to GPU
    ai_model = ai_model.cuda()

    optimizer = optim.Adam(ai_model.parameters(), lr=lr)

    epoch_loss = []
    losses = []

    ai_model.train()
    # Training loop
    for i in trange(epoch):
        for x in train_iter:
            # Move the input data to the GPU
            x = x.cuda()  
            # Forward pass through the ai_model
            y_pred = ai_model(x)  
            # Remove unnecessary dimensions from the predictions
            y_pred = y_pred.squeeze()  
            # # Clear the gradients of the optimizer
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
    with open('model_QMH_L3_door_v11.pt', 'wb') as f:
        torch.save(ai_model, f) 
    f.close()
    # Plot the epoch loss
    plt.plot(epoch_loss)
    plt.savefig('loss_QMH_L3_door_v11.png')
