from define import *


def plot_short(testSeq, file_name, i):
    plt.plot(testSeq)
    # plt.ylim(0, 1)
    # 设置标题和图例
    plt.title(f'{file_name}_{i}')

    # 显示图形
    os.chdir(watch_path)
    plt.savefig(f'{file_name}_{i}.png')
    plt.close('all')


def save_csv(file_name, signal, index):
    # 将数据保存到csv文件中
    signal = pd.DataFrame(signal)
    # 将NaN值替换为0
    signal.fillna(0, inplace=True)
    os.chdir(signal_path)
    signal.to_csv('信号_'+file_name+'.csv', index=False)
    print('信号已保存')

    index = pd.DataFrame(index)
    os.chdir(index_path)
    index.to_csv('序号_'+file_name+'.csv', index=False)
    print('序号已保存')


def process(month):
    pickle_path = fr'E:\{bld}\{lift}\{month}\pickle'
    os.chdir(pickle_path)
    file_name = f'{bld}_{lift}_Door_{month}'
    with open(file_name, 'rb') as f:
        dataset = pickle.load(f)

    signal = []
    index = []

    for i in trange(len(dataset)):
        seq = dataset[i]
        testSeq = seq['Door'].tolist()

        if len(testSeq) < input_size:
            num_zeros_to_add = input_size-len(testSeq)
            testSeq += [0]*num_zeros_to_add
        else:
            testSeq = testSeq[:input_size]

        signal += testSeq
        index.append(i)

        if test_flag:
            plot_short(testSeq, file_name, i)

    if not test_flag:
        signal = np.array(signal).reshape(-1, input_size)
        save_csv(file_name, signal, index)


if __name__ == '__main__':
    # 是否为测试情况，测试只画图不存csv
    test_flag = False

    for month in months:
        print('处理中：', bld, lift, month)
        process(month)
