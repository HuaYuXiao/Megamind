import sys
sys.path.insert(0, 'E:\WPS\L1\Motor_CAE\代码')
from define import *

def plotShort(testSeq, fileName, i):
    plt.plot(testSeq)
    # plt.ylim(0, 1)
    # 设置标题和图例
    plt.title(f'{fileName}_{i}')

    # 显示图形
    os.chdir(watchPath)
    plt.savefig(f'{fileName}_{i}.png')
    plt.close('all')


def save_csv(fileName, signal, index):
    # 将数据保存到csv文件中
    signal = pd.DataFrame(signal)
    # 将NaN值替换为0
    signal.fillna(0, inplace=True)
    chdir(signalPath)
    signal.to_csv('信号_'+fileName+'.csv', index=False)

    index = pd.DataFrame(index)
    chdir(indexPath)
    index.to_csv('序号_'+fileName+'.csv', index=False)


def main(month):
    fileName = f'{modelName}_{month}'
    picklePath = fr'E:\{building}\{lift}\{month}\pickle'

    os.chdir(picklePath)
    with open(f'{pklName}_{month}.pkl', 'rb') as f:
        dataset = pickle.load(f)

    signal = []
    index = []

    for i in trange(len(dataset)):
        seq = dataset[i]
        testSeq = seq[cpnt]

        # 使用线性插值将序列拉伸到指定长度
        testSeq = np.interp(np.linspace(0, 1, inputSize),
                            np.linspace(0, 1, len(testSeq)),
                            testSeq)

        # 找到包含 NaN 的位置
        nan_indices = np.isnan(testSeq)
        # 使用布尔索引将 NaN 替换为零
        testSeq[nan_indices] = 0

        testSeq /= max(testSeq)
        # 将数组中的所有元素舍入到两位小数
        testSeq = np.round(testSeq, decimals=3)

        signal += testSeq.tolist()
        index.append(i)

        if testFlag:
            plotShort(testSeq, fileName, i)

    if not testFlag:
        signal = np.array(signal).reshape(-1, inputSize)
        save_csv(fileName, signal, index)


if __name__ == '__main__':
    # 是否为测试情况，测试只画图不存csv
    testFlag = False

    for month in months:
        print('处理中：', building, lift, month)
        try:
            main(month)
        except FileNotFoundError as e:
            print(e)
        except PermissionError as e:
            print(e)
