from define import *


def plt_fig(sequence, file_name, segID):
    # 将thisDate向下舍入到最接近的整minute
    thisDate = sequence.index[0].floor('D')
    if thisDate not in dateList:
        return

    fig, ax1 = plt.subplots()
    color = 'tab:blue'

    lns1 = ax1.plot(sequence['Door'],
                    linestyle='-',
                    linewidth=2,
                    color='#1F77B4',
                    label='Door')

    lns2 = ax1.plot(sequence['Brake'],
                    linestyle='-',
                    linewidth=2,
                    color='#2C9F2C',
                    label='Brake')

    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylim([0, 0.9])
    ax1.set_ylabel('Door/Brake Current (A)', color=color)

    # instantiate a second axes that shares the same x-axis
    ax2 = ax1.twinx()
    color = 'tab:red'

    lns4 = ax2.plot(sequence['Motor'],
                    linestyle='-',
                    linewidth=2,
                    color=color,
                    label='Motor')

    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
    ax2.set_ylim([0, 40])

    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1 + lns2 + lns4
    labs = [l.get_label() for l in lns]

    # ax1.legend(lns, labs, ncol=4, loc='upper center')
    ax1.legend(lns, labs)

    start = str(sequence.index[0])
    end   = str(sequence.index[-1])

    plt.title(f'{start} -> {end}')
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(f'{file_name} #{segID} duration: {duration}s')

    plt.savefig(f'{file_name}_#{segID}.jpg')
    plt.close('all')


def process(floor, month):
    pickle_path = fr'E:\PV\{floor}\{month}\pickle'
    fig_path = fr'E:\PV\{floor}\{month}\figDoor'
    
    # 如果输出文件夹不存在，则创建它
    if not os.path.exists(fig_path):
        os.makedirs(fig_path)
    # 检查文件夹是否非空
    elif os.listdir(fig_path):  
        print(f"{fig_path} is not empty")
        # return
    
    os.chdir(pickle_path)
    file_name = f'PV_{floor}_Door_{month}'
    with open(f'{file_name}.pkl', 'rb') as f:
        dataset = pickle.load(f)

    os.chdir(fig_path)
    for i in trange(len(dataset)):
        seq = dataset[i]
        seq['Time'] = pd.to_datetime(seq['Time'])
        seq=seq.set_index('Time')

        plt_fig(seq, file_name, i)


if __name__ == '__main__':
    # 假设你有一组散乱的日期列表
    dateList = ['2023-01-08', '2023-01-19','2023-01-30',
                '2023-02-01', '2023-02-10', '2023-02-22', '2023-02-26',
                '2023-03-05', '2023-03-16', '2023-03-27', '2023-03-29',
                '2023-04-08', '2023-04-18',
                '2023-05-10', '2023-05-21',
                '2023-06-01', '2023-06-13', '2023-06-24',
                '2023-07-05', '2023-07-06', '2023-07-16', '2023-07-27',
                '2023-08-07', '2023-08-18', '2023-08-29']
    # 将日期列表转换为numpy.datetime64对象
    dateList = np.array(dateList, dtype='datetime64')

    for month in months:
        print('processing:', floor, month)
        process(floor, month)
