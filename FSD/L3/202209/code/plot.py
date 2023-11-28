import os
import pickle
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
import pandas as pd
import warnings

warnings.filterwarnings('ignore')


def PlotOneBrake(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize': (fig_L, fig_W)})
    sns.set(font_scale=fontsize)
    fig, ax1 = plt.subplots()
    color = 'tab:blue'

    lns1 = ax1.plot(sequence['Door_KF'], 
                    linestyle='-',
                    linewidth=linewidth, 
                    color='#1F77B4', 
                    label='Door')
    
    lns2 = ax1.plot(sequence['Brake_KF'], 
                    linestyle='-',
                    linewidth=linewidth, 
                    color='#2C9F2C', 
                    label='Brake')
    
    lns3 = ax1.plot(sequence['Safety'], 
                    linestyle='-',
                    linewidth=linewidth, 
                    color='#9467BD', 
                    label='Safety')

    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)

    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'

    lns4 = ax2.plot(sequence['Motor'], 
                    linestyle='-',
                    linewidth=linewidth, 
                    color=color, 
                    label='Motor')
    
    lns5 = ax2.plot(sequence['Resv1_KF'], 
                linestyle='-',
                linewidth=linewidth, 
                color='#bbe81a', 
                label='Resv-1')
    
    ax2.grid(False)
    ax2.set_ylabel('Motor/Resv-1 Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
    # ax2.set_ylim([0,35])

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1 + lns2+lns3+lns4+lns5
    labs = [l.get_label() for l in lns]

    ax1.legend(lns, labs, ncol=4, loc='upper center')

    plt.title('Current Signals:' + str(sequence.index[0]) +'---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(fileID + '-' + '#' + str(segID) + '[Duration:' + str(duration) + 's]')


# os.chdir("/home/gyj/Desktop/qiefen/QEH_dataset/")
with open('FSD_L3_DoorSegList_202209', 'rb') as f:  # loss data has been imputated
    dataset = pickle.load(f)

for i in range(len(dataset)):

    print(f'plot the {i+1} / {len(dataset)} th figure')

    seq = dataset[i]
    seq['Time'] = pd.to_datetime(seq['Time'])
    seq=seq.set_index('Time')

    PlotOneBrake(seq, 'FSD_L3_202209', 10, 12, 5, 1.5, 2)

    plt.savefig('figure/FSD_L3_202209_#'+str(i+1)+'.png', bbox_inches='tight')

