from model import *


def pre_data():
    os.chdir(signal_path)
    # Read the CSV files
    data1 = pd.read_csv(f'信号_{bld}_{lift}_Door_202307.csv')
    data2 = pd.read_csv(f'信号_{bld}_{lift}_Door_202308.csv')
    data3 = pd.read_csv(f'信号_{bld}_{lift}_Door_202309.csv')
    # Concatenate the 数据
    train_data = pd.concat([data1, data2, data3], ignore_index=True)
    train_data = np.array(train_data)
    # convert it to PyTorch FloatTensor
    train_data = torch.FloatTensor(train_data)
    # Create 数据 loaders for training and testing
    train_iter = data.DataLoader(train_data, batch_size, shuffle=True, drop_last=True)

    return train_iter


def save_model(ai_model, epoch_loss):
    # Set the current working directory
    os.chdir(model_path)
    with open(f'{model_version}.pt', 'wb') as f:
        torch.save(ai_model, f)
    f.close()

    # Plot the epoch loss
    plt.plot(epoch_loss)
    plt.savefig(f'{model_version}.png')
    plt.close('all')

    source_file = fr'{code_path}\模型\model.py'
    # 使用shutil库的copy函数进行拷贝
    shutil.copy(source_file, model_path)


if __name__ == '__main__':
    model_version = f'{bld}_{lift}_Door1_v1'

    train_iter = pre_data()

    # Create an instance of the LSTM AutoEncoder 模型
    ai_model = CNN_AE()
    # Move the 模型 to GPU
    ai_model = ai_model.cuda()

    optimizer = optim.Adam(ai_model.parameters(), lr=lr)

    epoch_loss = []
    losses = []

    ai_model.train()
    # Training loop
    for i in trange(epoch):
        for x in train_iter:
            # Move the input 数据 to the GPU
            x = x.cuda()  
            # Forward pass through the ai_model
            y_pred = ai_model(x)
            # 使用pad函数补零，在每个维度上分别补0个和1个
            output_size = y_pred.size(1)
            y_pred = F.pad(y_pred, (0, input_size-output_size))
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
            # Update the 模型 parameters using the gradients
            optimizer.step()

        # Compute the mean loss for the current epoch
        epoch_loss.append(np.mean(losses))  
        # Reset the loss list for the next epoch
        losses = [] 

    save_model(ai_model, epoch_loss)
