from define import *


def plt_fig(sequence, month, segID):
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
    ax1.set_ylim([0, 3])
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
    ax2.set_ylim([0, 50])

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1 + lns2 + lns3 + lns4
    labs = [l.get_label() for l in lns]

    ax1.legend(lns, labs, ncol=4, loc='upper center')

    plt.title(str(sequence.index[0]) + ' -> ' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(f'{bld} {lift} {month} {pklTp} #{segID} {duration}s')

    # 如果输出文件夹不存在，则创建它
    fig_path = fr'E:\{bld}\{lift}\{month}\fig{cpnt}'
    if not os.path.exists(fig_path):
        os.makedirs(fig_path)
    # 检查文件夹是否非空
    # elif os.listdir(fig_path):
    #     print(fig_path+' is not empty')
        # return
    os.chdir(fig_path)

    plt.savefig(f'{bld} {lift} {month} {pklTp} #{segID}.png', bbox_inches='tight')
    plt.close('all')


def process(month):
    pickle_path = fr'E:\{bld}\{lift}\{month}\pickle'
    os.chdir(pickle_path)
    pickle_name = f'{bld}_{lift}_{pklTp}_{month}'
    with open(pickle_name, 'rb') as f:
        dataset = pickle.load(f)

    for i in trange(100):
        seq = dataset[i]
        seq['Time'] = pd.to_datetime(seq['Time'])
        seq = seq.set_index('Time')

        plt_fig(seq, month, i)


if __name__ == '__main__':
    pklTp = 'Car'
    cpnt = 'Motor'

    for month in months:
        print('处理中：',bld, lift, month)
        try:
            process(month)
        except EOFError:
            print('\033[31mEOFError: Ran out of input\033[0m')
        except TypeError:
            print("\033[31mTypeError: a bytes-like object is required, not '_io.BufferedReader'\033[0m")
        except ModuleNotFoundError:
            print("\033[31mModuleNotFoundError: No module named 'pandas.core.indexes.numeric'\033[0m")
