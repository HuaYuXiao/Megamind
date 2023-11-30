import sys
sys.path.insert(0, r'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\EMSD\L5\Door_CAE\scripts')
from define import *


def plotShort(testSeq, fileName, i):
    plt.plot(testSeq)
    # plt.ylim(0, 1)
    # 设置标题和图例
    plt.title(f'{fileName}_{i}')

    # 显示图形
    chdir(watchPath)
    plt.savefig(f'{fileName}_{i}.jpg')
    plt.close('all')


def save_csv(fileName, signal, index):
    # 将数据保存到csv文件中
    signal = pd.DataFrame(signal)
    # 将NaN值替换为0
    signal.fillna(0, inplace=True)
    chdir(signalPath)
    signal.to_csv('signal_'+fileName+'.csv', index=False)

    index = pd.DataFrame(index)
    chdir(indexPath)
    index.to_csv('index_'+fileName+'.csv', index=False)


def main(month):
    fileName = f'{modelName}_{month}'
    picklePath = fr'{rootPath}\{month}\pickle'

    os.chdir(picklePath)
    with open(f'{pklName}_{month}.pkl', 'rb') as f:
        dataset = pickle.load(f)

    signal = []
    index = []

    for i in trange(len(dataset)):
        seq = dataset[i]
        testSeq = seq[cpnt].tolist()

        if len(testSeq) < inputSize:
            testSeq += [0]*(inputSize-len(testSeq))
        elif len(testSeq) > inputSize:
            testSeq = testSeq[:inputSize]

        # 归一化处理
        testSeq = [x / max(testSeq) for x in testSeq]

        signal += testSeq
        index.append(i)

        if testFlag and i < 100:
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
