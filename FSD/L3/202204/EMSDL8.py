import os
import pandas as pd
import pickle
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates


with open('new', 'rb') as f:
    dataset = pickle.load(f)

# # 获取当前文件夹下的所有文件
# files = os.listdir()

# # 遍历文件列表
# for file in files:
#     # 判断文件是否为.xls文件
#     if file.endswith('.xls'):
#         # 读取.xls文件
#         df = pd.read_excel(file)
        
#         # 将文件名的扩展名改为.csv
#         csv_file = file.replace('.xls', '.csv')
        
#         # 将DataFrame保存为.csv文件
#         df.to_csv(csv_file, index=False)
        
#         print(f"转换成功：{file} -> {csv_file}")


list = pd.read_csv('data.csv')  # eventlog得到的表格


def get_first_time(df):
    return df.iloc[0]['Time']


dataset1 = sorted(dataset, key=get_first_time)

time_list = [df.iloc[0]['Time'] for df in dataset1]

ab_list = []  # 提取出所有door_abnormal
for i in range(len(list)):
    t = pd.to_datetime(list.loc[i, 'Time'])
    time_list.append(t)
    time_list.sort()
    position = time_list.index(t)
    x = dataset1[position-1]
    ab_list.append(x)
    time_list.remove(t)

def PlotOneBrake(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize': (fig_L, fig_W)})
    sns.set(font_scale=fontsize)
    fig, ax1 = plt.subplots()
    color = 'tab:blue'

    lns1 = ax1.plot(sequence['Door'], linestyle='-',
                    linewidth=linewidth, color='#1F77B4', label='Door')
    ax1.set_ylim(-0.2,1.2)

    lns2 = ax1.plot(sequence['Brake'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake')

    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)

    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    ax2.set_ylim(-1,36)
    
    lns6 = ax2.plot(sequence['Motor'], linestyle='-',
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1 + lns2 + lns6
    labs = [l.get_label() for l in lns]

    ax1.legend(lns, labs, ncol=4, loc='upper center')

    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(fileID + '-' + '#' + str(segID) + '    [ Duration: ' + str(duration)  + ']')
    plt.savefig(fileID + '-' + '#' + str(segID))
    plt.close()

os.chdir("figure_door/")
for i in range(len(ab_list)):  # 画图保存
    seq = ab_list[i]
    seq['Time'] = pd.to_datetime(seq['Time'])  # convert to datetime
    seq = seq.set_index('Time')
    PlotOneBrake(seq, 'FSD', i, 12, 5, 1.5, 2)

