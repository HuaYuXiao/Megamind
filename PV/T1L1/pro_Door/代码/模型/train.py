from define import *
from model import ai_model


if __name__ == '__main__':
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
    with open('PV_T1L1_Door_v1.pt', 'wb') as f:
        torch.save(ai_model, f) 
    f.close()
    # Plot the epoch loss
    plt.plot(epoch_loss)
    plt.savefig('PV_T1L1_Door_v1.png')
