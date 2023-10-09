from define import *


def plot(test_seq, file_name, i, j):
    plt.plot(test_seq)
    plt.ylim(0, 1)
    # 设置标题和图例
    plt.title(f'{file_name}_{i}-{j}')

    # 显示图形
    os.chdir(watch_path)
    plt.savefig(f'{file_name}_{i}-{j}.png')
    plt.close('all')


def save_csv(file_name, normal, index):
    # 将数据保存到csv文件中
    normal = pd.DataFrame(normal)
    # 将NaN值替换为0
    normal.fillna(0, inplace=True)
    os.chdir(normal_path)
    normal.to_csv('信号_'+file_name+'.csv', index=False)
    print('信号已保存')

    index = pd.DataFrame(index)
    os.chdir(index_path)
    index.to_csv('序号_'+file_name+'.csv', index=False)
    print('序号已保存')


def process(month):
    pickle_path = fr'E:\WCH\{lift}\{month}\pickle'
    os.chdir(pickle_path)
    file_name = f'WCH_{lift}_Door_{month}'
    with open(file_name, 'rb') as f:
        dataset = pickle.load(f)

    normal = []
    index = []

    for i in trange(len(dataset)):
        seq = dataset[i]
        test_seq = seq['Door'].tolist()

        # 先初筛一遍，提升工作效率
        if max(test_seq) > threshold_max:
            for j in range(0, len(test_seq), input_size):
                # 获取当前小段
                segment = test_seq[j:j + input_size]
                # 检查segment是否为空，将满足条件的小段加入normal列表
                if segment and max(segment) > threshold_max:
                    # 检查列表长度是否小于50，使用列表相加操作符 "+" 来补零
                    if len(segment) < input_size:
                        num_zeros_to_add = input_size-len(segment)
                        segment += [0]*num_zeros_to_add
                    # 对数据进行归一化
                    segment = [x / max(segment) for x in segment]
                    normal += segment
                    index.append(i)
                    
                    if test_flag:
                        plot(segment, file_name, i, int(j/input_size))

    if not test_flag:
        normal = np.array(normal).reshape(-1, input_size)
        save_csv(file_name, normal, index)


if __name__ == '__main__':
    # 是否为测试情况，测试只画图不存csv
    test_flag = False

    for month in months:
        print('处理中：', lift, month)
        process(month)
