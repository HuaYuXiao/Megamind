import sys
sys.path.insert(0, 'E:\WPS\L1\Door_CAE\代码')
from define import *


def plt_fig(sequence, cpnt, month, segID):
    fig, ax1 = plt.subplots()

    lns1 = ax1.plot(sequence['Door'],color='#1F77B4',label='Door',linewidth=4 if cpnt == 'Door' else 2)
    lns2 = ax1.plot(sequence['Brake'],color='#2C9F2C',label='Brake',linewidth=4 if cpnt == 'Brake' else 2)

    ax1.tick_params(axis='y', labelcolor=colorLeft)
    ax1.set_ylim([0, 0.6])
    ax1.set_ylabel('Door/Brake Current (A)', color=colorLeft)

    # instantiate a second axes that shares the same x-axis
    ax2 = ax1.twinx()
    lns4 = ax2.plot(sequence['Motor'],color=colorRight,label='Motor',linewidth=4 if cpnt == 'Motor' else 2)
    ax2.grid(False)
    # we already handled the x-label with ax1
    ax2.set_ylabel('Motor Current (A)', color=colorRight)  
    ax2.tick_params(axis='y', labelcolor=colorRight)
    ax2.set_ylim([0, 30])
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))

    # otherwise the right y-label is slightly clipped       
    fig.tight_layout()  
    # set all labels in one legend
    lns = lns1 + lns2 + lns4
    labs = [l.get_label() for l in lns]

    ax1.legend(lns, labs, loc='upper right')

    plt.title(str(sequence.index[0]) + ' -> ' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(f'{building} {lift} {cpnt} {month} #{segID} {duration}s')

    plt.savefig(f'{building}_{lift}_{cpnt}_{month} #{segID}.png', bbox_inches='tight')
    plt.close('all')


def main(month):
    picklePath = fr'E:\{building}\{lift}\{month}\pickle'
    
    for cpnt in ['Door', 'Car']:
        os.chdir(picklePath)
        with open(f'{building}_{lift}_{cpnt}_{month}', 'rb') as f:
            dataset = pickle.load(f)

        # 如果输出文件夹不存在，则创建它
        figPath = fr'E:\{building}\{lift}\{month}\fig{cpnt}'
        chdir(figPath)
        for i in trange(100):
            seq = dataset[i]
            seq['Time'] = pd.to_datetime(seq['Time'])
            seq = seq.set_index('Time')

            plt_fig(seq, cpnt, month, i)


if __name__ == '__main__':
    main('202304')
    exit()
    for month in months:
        print('处理中：', building, lift, month)
        try:
            main(month)
        except EOFError:
            print('EOFError: Ran out of input')
        except TypeError:
            print("TypeError: a bytes-like object is required, not '_io.BufferedReader'")
        except ModuleNotFoundError:
            print("ModuleNotFoundError: No module named 'pandas.core.indexes.numeric'")



    ax2.grid(False)
    # we already handled the x-label with ax1
    ax2.set_ylabel('Motor Current (A)', color=colorRight)  
    ax2.tick_params(axis='y', labelcolor=colorRight)
    ax2.set_ylim([0, 50])

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1 + lns2 + lns4
    labs = [l.get_label() for l in lns]

    ax1.legend(lns, labs, loc='upper right')

    plt.title(str(sequence.index[0]) + ' -> ' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(f'{building} {lift} {cpnt} {month} #{segID} {duration}s')

    plt.savefig(f'{building}_{lift}_{cpnt}_{month} #{segID}.png', bbox_inches='tight')
    plt.close('all')


def main(month):
    picklePath = fr'E:\{building}\{lift}\{month}\pickle'
    os.chdir(picklePath)

    for cpnt in ['Door', 'Car']:
        with open(f'{building}_{lift}_{cpnt}_{month}', 'rb') as f:
            dataset = pickle.load(f)

        # 如果输出文件夹不存在，则创建它
        figPath = fr'E:\{building}\{lift}\{month}\fig{cpnt}'
        chdir(figPath)
        for i in trange(100):
            seq = dataset[i]
            seq['Time'] = pd.to_datetime(seq['Time'])
            seq = seq.set_index('Time')

            plt_fig(seq, cpnt, month, i)


if __name__ == '__main__':
    main('202304')
    exit()
    for month in months:
        print('处理中：', building, lift, month)
        try:
            main(month)
        except EOFError:
            print('EOFError: Ran out of input')
        except TypeError:
            print("TypeError: a bytes-like object is required, not '_io.BufferedReader'")
        except ModuleNotFoundError:
            print("ModuleNotFoundError: No module named 'pandas.core.indexes.numeric'")
