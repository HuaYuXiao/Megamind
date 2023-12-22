import sys
sys.path.insert(0, r'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\EMSD\L5\Door_CAE\scripts')
from define import *


def getScore(month):
    os.chdir(signalPath)
    normal_name = f'signal_{modelName}_{month}.csv'
    normal = pd.read_csv(normal_name)

    os.chdir(fr'{modelPath}\{modelVersion}')
    model = torch.load(f'{modelName}_{modelVersion}.pt')
    model = model.cuda()
    model.eval()

    test_data = torch.FloatTensor(np.array(normal))
    test_iter = data.DataLoader(test_data, batchSize, shuffle=False, drop_last=True)

    wholeScore = []
    for each_data in tqdm(test_iter):
        each_data = each_data.cuda()
        yPred = model(each_data)
        # 使用pad函数补零，在每个维度上分别补0个和1个
        outputSize = yPred.size(1)
        yPred = F.pad(yPred, (0, inputSize - outputSize))
        yPred = yPred.squeeze()

        for i in range(batchSize):
            s = nn.MSELoss(reduction='mean')(each_data[i], yPred[i]).cpu().detach().numpy()
            s = float(s)
            s = round(magnification*s, 2)

            wholeScore.append(s)

    return wholeScore


def drawScatter(score, month):
    # 绘制散点图，根据条件设置散点颜色
    colors = np.where(np.array(score) > thresAbnormal, 'red', 'green')
    plt.scatter(range(len(score)), 
                score, 
                c=colors, 
                marker='o', 
                s=1, 
                alpha=0.5)
    # 绘制异常阈值的分割线
    plt.axhline(y=thresAbnormal, 
                color='blue', 
                linestyle='--')

    # 计算平均分布的刻度位置
    numPoints = len(score)
    step = numPoints // len(monthsTest)
    xPositions = [i * step + step // 2 for i in range(len(monthsTest))]
    # 设置x轴刻度标签、位置和字体大小
    plt.xticks(xPositions, monthsTest)
    plt.ylabel('分数')
    plt.title(month+'的散点图')
    
    chdir(scatterPath)
    plt.savefig(f'散点图_{month}.png')
    plt.close('all')


def draw_KDE(score, month):
    # 将 y 轴数据转换为 NumPy 数组
    y_array = np.array(score)
    # 使用高斯核密度估计
    kde = gaussian_kde(y_array)
    # 生成一系列 x 值，用于绘制曲线
    x_vals = np.linspace(min(y_array), max(y_array), 1000)
    # 计算每个 x 值的核密度估计值
    density_vals = kde(x_vals)

    # 绘制概率分布曲线
    plt.plot(x_vals, density_vals, color='red')

    plt.xlabel('分数')
    plt.ylabel('概率密度图')
    plt.title(month+'的概率密度图')

    chdir(KDEPath)
    plt.savefig(f'KDE_{month}.png')
    plt.close('all')

    
def main(month):
    wholeScore = getScore(month)
    drawScatter(wholeScore, month)
    # draw_KDE(wholeScore, month)

    return wholeScore


if __name__ == '__main__':
    modelVersion = 'v1'

    allScore = []
    for each_month in monthsTest:
        print('处理中：'+each_month)
        wholeScore = main(each_month)
        allScore += wholeScore
    drawScatter(allScore, 'all')
    # draw_KDE(allScore, 'all')
    