from define import *
from model import ai_model


def get_train_data():
    # Set the current working directory
    os.chdir(normal_path)
    # 获取文件夹下所有的.csv文件
    csv_files = [f for f in os.listdir(normal_path) if f.endswith('.csv')]
    # 初始化一个空的DataFrame
    train_data = pd.DataFrame()
    # 逐个读取并整合.csv文件
    for csv_file in csv_files:
        each_data = pd.read_csv(csv_file)
        train_data = train_data.append(each_data, ignore_index=True)
    # 将整合后的数据转换为PyTorch FloatTensor
    train_data = torch.FloatTensor(np.array(train_data))
    # Create data loaders for training and testing
    train_iter = data.DataLoader(train_data, batch_size, shuffle=True, drop_last=True)

    return train_iter


if __name__ == '__main__':
    train_iter = get_train_data()

    # Create an instance of the LSTM AutoEncoder model
    ai_model = ai_model(input_size, lstm_big_size, lstm_small_size, fc_size, batch_size)
    # Move the model to GPU
    ai_model = ai_model.cuda()

    optimizer = optim.Adam(ai_model.parameters(), lr=lr)

    epoch_loss = []
    losses = []

    ai_model.train()
    # Training loop
    for i in trange(epoch):
        # Reset the loss list for the next epoch
        losses = []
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

    os.chdir(model_path)
    with open('PV_T2L1_Door_v5.pt', 'wb') as f:
        torch.save(ai_model, f) 
    f.close()


    # 绘制损失曲线
    plt.plot(epoch_loss)

    plt.title('Loss Curve')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend(['Train'], loc='upper right')
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(f'PVT_T2L1_Door_LAE_v5.png')
    plt.close('all')
