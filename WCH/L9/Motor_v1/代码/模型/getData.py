from define import *


def plot_short(test_seq, month, i, j):
    file_name = f'{bld}_{lift}_{pklTp}_{month}'
    plt.plot(test_seq)
    plt.ylim(0, 1)
    # 设置标题和图例
    plt.title(f'{file_name}_{i}-{j}')

    # 显示图形
    os.chdir(watch_path)
    plt.savefig(f'{file_name}_{i}-{j}.png')
    plt.close('all')


def save_csv(month, signal, index):
    file_name = f'{bld}_{lift}_{pklTp}_{month}'
    # 将数据保存到csv文件中
    signal = pd.DataFrame(signal)
    # 将NaN值替换为0
    signal.fillna(0, inplace=True)
    if not os.path.exists(signal_path):
        os.makedirs(signal_path)
    os.chdir(signal_path)
    signal.to_csv('信号_'+file_name+'.csv', index=False)
    print('信号已保存')

    index = pd.DataFrame(index)
    # Save the list，如果输出文件夹不存在，则创建它
    if not os.path.exists(index_path):
        os.makedirs(index_path)
    os.chdir(index_path)
    index.to_csv('序号_'+file_name+'.csv', index=False)
    print('序号已保存')


def process(month):
    pickle_path = fr'E:\{bld}\{lift}\{month}\pickle'
    os.chdir(pickle_path)
    pklNm = f'{bld}_{lift}_{pklTp}_{month}'
    with open(pklNm, 'rb') as f:
        dataset = pickle.load(f)

    signal = []
    index = []

    for i in trange(len(dataset)):
        seq = dataset[i]
        test_seq = seq[cpnt].tolist()

        # 先初筛一遍，提升工作效率
        if max(test_seq) > threshold_max:
            for j in range(0, len(test_seq), input_size):
                # 获取当前小段
                segment = test_seq[j:j + input_size]
                # 检查segment是否为空，将满足条件的小段加入signal列表
                if segment and max(segment) > threshold_max:
                    # 检查列表长度是否小于50，使用列表相加操作符 "+" 来补零
                    if len(segment) < input_size:
                        num_zeros_to_add = input_size-len(segment)
                        segment += [0]*num_zeros_to_add
                    signal += segment
                    index.append(i)
                    
                    if test_flag:
                        plot_short(segment, month, i, int(j/input_size))

    if not test_flag:
        signal = np.array(signal).reshape(-1, input_size)
        save_csv(month, signal, index)


if __name__ == '__main__':
    # 是否为测试情况，测试只画图不存csv
    test_flag = False

    for month in months:
        print('处理中：', bld, lift, month)
        process(month)
