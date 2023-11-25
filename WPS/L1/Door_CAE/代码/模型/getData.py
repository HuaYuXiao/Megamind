import sys
sys.path.insert(0, 'D:\Github\A-Novel-Self-supervised-Approach-for-Anomaly-Detection-of-Lifts-Based-on-LTSM-Autoencoder\WPS\L1\Door_CAE\代码')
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
    with open(fileName+'.pkl', 'rb') as f:
        dataset = pickle.load(f)

    signal = []
    index = []

    for i in trange(len(dataset)):
        seq = dataset[i]
        testSeq = seq[cpnt].tolist()

        # 如果testSeq的长度小于inputSize
        if len(testSeq) < inputSize:
            if len(testSeq) > validLen:
                # 补零至inputSize
                testSeq += [0] * (inputSize - len(testSeq))
                signal += testSeq
                index.append(i)
            else:
                continue
        else:
            # 如果testSeq的长度大于inputSize
            for j in range(0, len(testSeq), inputSize):
                # 每隔inputSize切分一次
                part = testSeq[j:j + inputSize]
                # 至少时长4秒才算有效
                if len(part) > validLen:
                    # 补零至inputSize
                    signal += part + [0] * (inputSize - len(part))
                    index.append(i)
                else:
                    continue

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
        main(month)
