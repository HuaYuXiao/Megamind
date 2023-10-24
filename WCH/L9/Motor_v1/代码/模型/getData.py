from define import *


def plot_short(testSeq, i):
    plt.plot(testSeq)
    plt.ylim(0, 1)
    # 设置标题和图例
    plt.title(f'{fileNm}_{i}')

    # 显示图形
    if not os.path.exists(watch_path):
        os.makedirs(watch_path)
    os.chdir(watch_path)
    plt.savefig(f'{fileNm}_{i}.png')
    plt.close('all')


def save_csv(signal, index):
    # 将数据保存到csv文件中
    signal = pd.DataFrame(signal)
    # 将NaN值替换为0
    signal.fillna(0, inplace=True)
    if not os.path.exists(signal_path):
        os.makedirs(signal_path)
    os.chdir(signal_path)
    signal.to_csv('信号_'+fileNm+'.csv', index=False)
    print('信号已保存')

    index = pd.DataFrame(index)
    # Save the list，如果输出文件夹不存在，则创建它
    if not os.path.exists(index_path):
        os.makedirs(index_path)
    os.chdir(index_path)
    index.to_csv('序号_'+fileNm+'.csv', index=False)
    print('序号已保存')


def process(month):
    global fileNm
    fileNm = f'{bld}_{lift}_{cpnt}_{month}'
    pickle_path = fr'E:\{bld}\{lift}\{month}\pickle'
    os.chdir(pickle_path)
    pklNm = f'{bld}_{lift}_{pklTp}_{month}'
    with open(pklNm, 'rb') as f:
        dataset = pickle.load(f)

    signal = []
    index = []

    for i in trange(len(dataset)):
        seq = dataset[i]
        testSeq = seq[cpnt]

        # 将testSeq归一化到0-1之间
        testSeq = (testSeq - testSeq.min()) / (testSeq.max() - testSeq.min())

        # 使用线性插值将序列拉伸到指定长度
        testSeq = np.interp(np.linspace(0, 1, iptSz),
                                       np.linspace(0, 1, len(testSeq)),
                                       testSeq)

        signal += testSeq.tolist()
        index.append(i)

        if test_flag:
            plot_short(testSeq, i)

    if not test_flag:
        signal = np.array(signal).reshape(-1, iptSz)
        save_csv(signal, index)


if __name__ == '__main__':
    # 是否为测试情况，测试只画图不存csv
    test_flag = True

    for month in months:
        print('处理中：', bld, lift, month)
        process(month)
