from model import *


def preData():
    os.chdir(signalPath)
    # 初始化一个空DataFrame
    trainData = pd.DataFrame()
    for month in monthsTrain:
        # 读取对应的.csv文件
        trainDataEach = pd.read_csv(f'signal_{modelName}_{month}.csv')
        # 将数据追加到trainData中
        trainData = pd.concat([trainData, trainDataEach], ignore_index=True)
    trainDataShape = trainData.shape
    trainData = np.array(trainData)
    # convert np.array to torch.FloatTensor
    trainData = torch.FloatTensor(trainData)
    # Create data.DataLoader for training and testing
    trainData = data.DataLoader(trainData, batchSize, shuffle=True, drop_last=True)

    return trainData, trainDataShape


def saveModel(model, trainDataShape, epochLoss):
    # 保存模型文件
    modelPathv = fr'{modelPath}\{modelVersion}'
    chdir(modelPathv)
    with open(f'{modelName}_{modelType}_{modelVersion}.pt', 'wb') as f:
        torch.save(model, f)

    # 使用shutil.copy进行拷贝
    sourceFile = fr'{codePath}\net\model.py'
    shutil.copy(sourceFile, modelPathv)


    # 绘制损失曲线
    plt.plot(epochLoss)

    plt.title('Loss Curve')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend(['Train'], loc='upper right')
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(f'{modelName}_{modelType}_{modelVersion}.png')
    plt.close('all')

    
    os.chdir(modelPath)
    # 配置日志
    logging.basicConfig(filename="Summary.log",
                        level=logging.INFO,
                        format="%(message)s",
                        encoding='utf-8')
    # 写入日志信息
    logging.info(modelVersion)
    logging.info(f"Time {datetime.now()}")
    logging.info(f"文件名称：{modelName}_{modelType}_{modelVersion}.pt")
    logging.info(f"训练数据：{trainDataShape[0]}条，去长补短至{trainDataShape[1]}维，有归一化")
    logging.info(f"Super Parameters: 卷积核={kernelSize}，步长={stride}，填充={padding}")
    logging.info(f"Loss Function: {criterion}")
    logging.info(f"Train result: {epoch}轮，收敛")
    logging.info(f"测试配置：倍率={magnification}，阈值={thresAbnormal}")
    logging.info("Test result: Not tested yet")
    logging.info("")
    # 关闭日志处理器，确保所有日志都被写入文件
    logging.shutdown()


if __name__ == '__main__':
    modelVersion = 'v4'

    trainData, trainDataShape = preData()

    # Create an instance of the CAE 模型
    model = CAE()
    # Move the 模型 to GPU
    model = model.cuda()

    optimizer = optim.Adam(model.parameters(), lr=lr)

    epochLoss = []
    losses = []

    model.train()
    # Training loop
    for i in trange(epoch):
        for x in trainData:
            # Move the input 数据 to the GPU
            x = x.cuda()  
            # Forward pass through the model
            yPred = model(x)
            # 使用F.pad补零到inputSize
            outputSize = yPred.size(1)
            yPred = F.pad(yPred, (0, inputSize-outputSize))
            # Remove unnecessary dimensions from the predictions
            yPred = yPred.squeeze()  
            # Clear the gradients of the optimizer
            optimizer.zero_grad()
            # Compute the loss
            loss = criterion(yPred, x).cuda()
            # Backward pass to compute the gradients
            loss.backward()
            # Store the loss value
            losses.append(loss.cpu().item())  
            # Update the 模型 parameters using the gradients
            optimizer.step()

        # Compute the mean loss for the current epoch
        epochLoss.append(np.mean(losses))  
        # Reset the loss list for the next epoch
        losses = [] 

    saveModel(model, trainDataShape, epochLoss)
