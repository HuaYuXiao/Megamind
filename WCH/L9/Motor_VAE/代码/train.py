from VAE import *


def pre_data():
    os.chdir(signal_path)
    # Read the CSV files
    data1 = pd.read_csv(f'{sgnNm}_202304.csv')
    data2 = pd.read_csv(f'{sgnNm}_202305.csv')
    data3 = pd.read_csv(f'{sgnNm}_202306.csv')
    # Concatenate the 数据
    train_data = pd.concat([data1, data2, data3], ignore_index=True)
    train_data = np.array(train_data)
    # convert it to PyTorch FloatTensor
    train_data = torch.FloatTensor(train_data)
    # Create 数据 loaders for training and testing
    train_iter = data.DataLoader(train_data, batch_size, shuffle=True, drop_last=True)

    return train_iter


def save_model(model, epoch_loss):
    mdNm = f'{bld}_{lift}_{cpnt}_{mdTp}_{mdVs}'

    # 保存模型文件
    mdPs = f'{model_path}\{mdVs}'
    if not os.path.exists(mdPs):
        os.makedirs(mdPs)
    os.chdir(mdPs)
    with open(f'{mdNm}.pt', 'wb') as f:
        torch.save(model, f)
    f.close()

    # 使用shutil库的copy函数进行拷贝
    source_file = fr'{code_path}\{mdTp}.py'
    shutil.copy(source_file, mdPs)

    # 绘制损失曲线
    plt.plot(epoch_loss)
    plt.savefig(f'{mdNm}.png')
    plt.close('all')

    # 打开或创建.txt文件来写入数据
    os.chdir(model_path)
    # 获取当前时间
    current_time = datetime.datetime.now()
    # 使用写入模式 "a"，指定编码为UTF-8
    with open("模型总结.txt", "a", encoding="utf-8") as file:
        file.write(f'{mdVs}')
        file.write('\n')
        # 写入当前时间
        file.write(f"生成时间：{current_time}")
        file.write('\n')
        # 写入文件名称
        file.write(f"文件名称：{mdNm}.pt")
        file.write('\n')
        # 写入其他数据
        file.write("训练数据：")
        file.write('\n')
        file.write("模型结构：")
        file.write('\n')
        file.write(f"训练效果：{epoch}轮，")
        file.write('\n')
        file.write("测试结果：未测试")
        file.write('\n\n')
    # 关闭文件
    file.close()


if __name__ == '__main__':
    mdVs = 'v1'

    train_iter = pre_data()

    # Create an instance of the V-AE（变分自编码器）模型
    model = VAE()
    # Move the 模型 to GPU
    model = model.cuda()

    optimizer = optim.Adam(model.parameters(), lr=lr)

    epoch_loss = []
    losses = []

    model.train()
    # Training loop
    for i in trange(epoch):
        for x in train_iter:
            # Move the input 数据 to the GPU
            x = x.cuda()
            # Forward pass through the model
            y_pred, mu, logvar = model(x)
            # Clear the gradients of the optimizer
            optimizer.zero_grad()

            # Compute the loss
            def vae_loss(recon_x, x, mu, logvar):
                # Reconstruction loss
                recon_loss = F.binary_cross_entropy(recon_x, x, reduction='sum')
                # KL divergence loss
                kl_loss = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
                return recon_loss + kl_loss            
            loss = vae_loss(y_pred, x, mu, logvar)
            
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

    save_model(model, epoch_loss)
