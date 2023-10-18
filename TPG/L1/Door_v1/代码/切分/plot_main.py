from define import *


def plt_fig(sequence, fileID, segID):
    sns.set(rc={'figure.figsize': (12, 5)})
    sns.set(font_scale=1.5)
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
    ax2.set_ylim([0, 50])

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1 + lns2 + lns3 + lns4
    labs = [l.get_label() for l in lns]

    ax1.legend(lns, labs, ncol=4, loc='upper center')

    plt.title(str(sequence.index[0]) + ' -> ' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(fileID + ' #' + str(segID) + ' duration:' + str(duration) + 's')


def process(month):
    pickle_path = fr'E:\TPG\{lift}\{month}\pickle'
    fig_path = fr'E:\TPG\{lift}\{month}\fig_door'

    os.chdir(pickle_path)
    with open(f'TPG_{lift}_Door_{month}', 'rb') as f:
        dataset = pickle.load(f)

    # 如果输出文件夹不存在，则创建它
    if not os.path.exists(fig_path):
        os.makedirs(fig_path)
    # 检查文件夹是否非空
    elif os.listdir(fig_path):
        print(fig_path+' is not empty')
        # return
    os.chdir(fig_path)
    for i in trange(100):
        seq = dataset[i]
        seq['Time'] = pd.to_datetime(seq['Time'])
        seq=seq.set_index('Time')

        plt_fig(seq, f'TPG {lift} {month}', i)

        plt.savefig('TPG_'+lift+'_'+month+'_#'+str(i)+'.png', bbox_inches='tight')
        plt.close('all')


if __name__ == '__main__':
    for month in months:
        print('处理中：', lift, month)
        try:
            process(month)
        except EOFError:
            print('\033[31mEOFError: Ran out of input\033[0m')
        except TypeError:
            print("\033[31mTypeError: a bytes-like object is required, not '_io.BufferedReader'\033[0m")
        except ModuleNotFoundError:
            print("\033[31mModuleNotFoundError: No module named 'pandas.core.indexes.numeric'\033[0m")
