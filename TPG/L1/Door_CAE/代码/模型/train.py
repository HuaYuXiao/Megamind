from model import *


def pre_data():
    os.chdir(signal_path)
    # Read the CSV files
    data1 = pd.read_csv(f'信号_{bld}_{lift}_Door_202307.csv')
    data2 = pd.read_csv(f'信号_{bld}_{lift}_Door_202308.csv')
    data3 = pd.read_csv(f'信号_{bld}_{lift}_Door_202309.csv')
    # Concatenate the 数据
    train_data = pd.concat([data1, data2, data3], ignore_index=True)
    print(train_data.shape)
    train_data = np.array(train_data)
    # convert it to PyTorch FloatTensor
    train_data = torch.FloatTensor(train_data)
    # Create 数据 loaders for training and testing
    train_iter = data.DataLoader(train_data, batch_size, shuffle=True, drop_last=True)

    return train_iter, train_data.shape


def save_model(model, train_data_shape, epoch_loss):
    # 保存模型文件
    mdPs = fr'{model_path}\{mdVs}'
    if not os.path.exists(mdPs):
        os.makedirs(mdPs)
    os.chdir(mdPs)
    with open(f'{mdNm}_{mdVs}.pt', 'wb') as f:
        torch.save(model, f)
    f.close()

    # 使用shutil库的copy函数进行拷贝
    source_file = fr'{code_path}\模型\model.py'
    shutil.copy(source_file, mdPs)


    # 绘制损失曲线
    plt.plot(epoch_loss)

    plt.title('Loss Curve')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend(['Train'], loc='upper right')
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(f'{mdNm}_CAE_{mdVs}.png')
    plt.close('all')


    # 打开或创建.txt文件来写入数据
    os.chdir(model_path)
    # 获取当前时间
    current_time = datetime.datetime.now()
    # 使用写入模式 "a"，指定编码为UTF-8
    with open("模型总结.txt", "a", encoding="utf-8") as file:
        file.write(mdVs)
        file.write('\n')
        # 写入当前时间
        file.write(f"生成时间：{current_time}")
        file.write('\n')
        # 写入文件名称
        file.write(f"文件名称：{mdNm}_{mdVs}.pt")
        file.write('\n')
        # 写入其他数据
        file.write(f"训练数据：{train_data_shape[0]}条，{train_data_shape[1]}维")
        file.write('\n')
        file.write(f"模型结构：卷积核={kernel_size}，步长={stride}，填充={padding}")    
        file.write('\n')
        file.write(f"训练效果：{epoch}轮，收敛")
        file.write('\n')
        file.write("测试结果：未测试")
        file.write('\n\n')
    # 关闭文件
    file.close()


def main():
    train_iter, train_data_shape = pre_data()

    # Create an instance of the CAE 模型
    ai_model = CAE()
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

    save_model(ai_model, train_data_shape, epoch_loss)


if __name__ == '__main__':
    mdVs = 'v5'

    main()
