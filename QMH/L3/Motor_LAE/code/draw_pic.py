import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates


fileID = 'QMH'
seg_id = [8156, 10614, 15955, 16470, 18988, 19384, 20715, 27910, 31602, 31662, 33827, 34823, 36748, 38011, 38047, 41067, 42395]
score = [4.096289, 3.465583, 2.5195794, 3.7725184, 3.498668, 5.434529, 3.346914, 4.528658, 10.502334, 3.3324146, 2.6567082, 3.2372746, 2.629726, 2.532156, 2.5327752, 3.274721, 2.760471]


def SaveOneBrake_KF(sequence, fileID, segID, each_score, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize': (fig_L, fig_W)})
    sns.set(font_scale=fontsize)
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns1 = ax1.plot(sequence['Door_KF'], linestyle='-',
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake A')

    lns3 = ax1.plot(sequence['Safety'], linestyle='-',
                    linewidth=linewidth, color='#9467BD', label='Safety')

    # ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)
    ax1.set_ylim([0, 1.6])

    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Motor_KF'], linestyle='-',
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
    ax2.set_ylim([0, 25])

    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    # ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1 + lns2 + lns3 + lns4
    labs = [l.get_label() for l in lns]
    #    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
    #               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    ax1.legend(lns, labs, ncol=4, loc='upper center')

    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(fileID + '-' + '#' + str(segID) + ' [Duration: ' + str(duration) + 's, score: ' + str(each_score))

    plt.savefig(fileID + '-' + '#' + str(segID))
    plt.close('all')

    return str(sequence.index[0]), str(sequence.index[-1])


os.chdir(r'E:\QMH\L3\20230612\QMH_Door\data\pickle')
doorseg_raw = pd.read_pickle('QMH_L3_Door_202305_py39')
os.chdir(r'E:\QMH\L3\20230612\QMH_Door\result\202305\new')


cnt = 0
for segID in seg_id:
    each_score=score[cnt]
    seq = doorseg_raw[segID]
    seq['Time'] = pd.to_datetime(seq['Time'])  # convert to datetime
    seq = seq.set_index('Time')  # set datetime-based index

    SaveOneBrake_KF(seq, fileID, segID,each_score, 12, 5, 1.5, 2)

    cnt+=1
