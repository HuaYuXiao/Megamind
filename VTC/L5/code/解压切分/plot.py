from 代码.define import *


def plt_fig(sequence, cpnt, month, segID):
    fig, ax1 = plt.subplots()
    color = 'tab:blue'

    lns1 = ax1.plot(sequence['Door'],
                    color='#1F77B4',
                    label='Door')

    lns2 = ax1.plot(sequence['Brake'],
                    color='#2C9F2C',
                    label='Brake')

    lns3 = ax1.plot(sequence['Safety'],
                    color='#9467BD',
                    label='Safety')

    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylim([0, 0.4])
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)

    # instantiate a second axes that shares the same x-axis
    ax2 = ax1.twinx()
    color = 'tab:red'

    lns4 = ax2.plot(sequence['Motor'],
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

    ax1.legend(lns, labs, loc='upper right')

    plt.title(str(sequence.index[0]) + ' -> ' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(f'{bld}_{lift}_{cpnt}_{month} #{segID} {duration}s')

    plt.savefig(f'{bld}_{lift}_{cpnt}_{month} #{segID}.png', bbox_inches='tight')
    plt.close('all')


def process(month):
    picklePath = fr'E:\{bld}\{lift}\{month}\pickle'
    os.chdir(picklePath)

    for cpnt in ['Door', 'Car']:
        with open(f'{bld}_{lift}_{cpnt}_{month}', 'rb') as f:
            dataset = pickle.load(f)

        # 如果输出文件夹不存在，则创建它
        figPath = fr'E:\{bld}\{lift}\{month}\fig{cpnt}'
        chdir(figPath)
        for i in trange(100):
            seq = dataset[i]
            seq['Time'] = pd.to_datetime(seq['Time'])
            seq = seq.set_index('Time')

            plt_fig(seq, cpnt, month, i)


if __name__ == '__main__':
    for month in months:
        print('处理中：', bld, lift, month)
        try:
            process(month)
        except EOFError:
            print('EOFError: Ran out of input')
        except TypeError:
            print("TypeError: a bytes-like object is required, not '_io.BufferedReader'")
        except ModuleNotFoundError:
            print("ModuleNotFoundError: No module named 'pandas.core.indexes.numeric'")
