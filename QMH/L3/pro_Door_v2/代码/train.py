from define import *
from model import *


def pre_data():
    os.chdir(feature_path)
    # 定义CSV文件列表
    csv_files = ['door_feature_202304.csv', 'door_feature_202305.csv', 'door_feature_202306.csv']  # 替换成你的CSV文件名称

    # 初始化一个空的DataFrame列表
    data_frames = []

    # 遍历CSV文件列表，加载数据并存储在DataFrame列表中
    for file in csv_files:
        data = pd.read_csv(file)
        data_frames.append(data)

    # 合并DataFrame列表中的数据
    combined_data = pd.concat(data_frames, ignore_index=True)

    # 数据预处理
    scaler = MinMaxScaler()
    data_scaled = scaler.fit_transform(combined_data)

    return data_scaled


if __name__ == '__main__':
    data_scaled = pre_data()

    # 输入特征维度
    input_dim = data_scaled.shape[1]  

    # 创建自编码器模型
    model = Autoencoder(input_dim, encoding_dim)

    # 转换数据为PyTorch张量
    data_tensor = torch.FloatTensor(data_scaled)

    # 创建数据加载器
    data_loader = DataLoader(TensorDataset(data_tensor), batch_size=batch_size, shuffle=True)

    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    # 存储损失函数值
    losses = []
    # 训练模型
    for epoch in trange(epochs):
        for batch in data_loader:
            input_data = batch[0]
            optimizer.zero_grad()
            output_data = model(input_data)
            loss = criterion(output_data, input_data)
            loss.backward()
            optimizer.step()
        losses.append(loss.item())

    os.chdir(model_path)
    # 保存模型权重
    torch.save(model.state_dict(), 'QM_L3_door_v15.pth')
    # 保存损失函数曲线图
    plt.plot(range(1, epochs + 1), losses, marker='o')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.title('Training Loss Curve')
    plt.savefig('loss_curve.png')
    plt.close('all')
