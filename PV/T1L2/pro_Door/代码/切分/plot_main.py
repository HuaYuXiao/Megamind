from define import *
# from function_PV import *


def plt_fig(sequence, fileID, segID):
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

    lns3 = ax1.plot(sequence['Safety'],
                    linestyle='-',
                    linewidth=2,
                    color='#9467BD',
                    label='Safety')

    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylim([0, 0.4])
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)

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
    lns = lns1 + lns2 + lns3 + lns4
    labs = [l.get_label() for l in lns]

    ax1.legend(lns, labs, ncol=4, loc='upper center')

    plt.title(str(sequence.index[0]) + ' -> ' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(fileID + ' #' + str(segID) + ' duration:' + str(duration) + 's')


def process(floor, month):
    print('processing: ', floor, month)
    pickle_path = fr'E:\PV\{floor}\{month}\pickle'
    fig_path = fr'E:\PV\{floor}\{month}\fig_door'
    
    # 如果输出文件夹不存在，则创建它
    if not os.path.exists(fig_path):
        os.makedirs(fig_path)
    # 检查文件夹是否非空
    elif os.listdir(fig_path):  
        print(f"{fig_path} is not empty")
        # return
    
    os.chdir(pickle_path)
    file_name = f'PV_{floor}_Door_{month}'
    with open(file_name, 'rb') as f:
        dataset = pickle.load(f)

    os.chdir(fig_path)
    for i in trange(100):
        seq = dataset[i]
        seq['Time'] = pd.to_datetime(seq['Time'])
        seq=seq.set_index('Time')

        plt_fig(seq, file_name, i)

        plt.savefig(f'{file_name}_#'+str(i)+'.png', bbox_inches='tight')
        plt.close('all')


if __name__ == '__main__':
    for floor in floors:
        for month in months:
            process(floor, month)
