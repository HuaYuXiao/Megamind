import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
import warnings


warnings.filterwarnings('ignore')

list_raw=['Motor',
        'Brake',
        'Safety',
        'Door',
        'Resv-1',
        'Resv-2',
        'Resv-3',
        'Distance']


def find_df(csv_path, first_data, last_data):
    # 获取文件夹下所有文件列表
    file_list = os.listdir(csv_path)

    for filename in file_list:
        file_date = filename.replace("QM L3_", "").replace(".csv", "")
        # 转换为日期格式
        file_date = pd.to_datetime(file_date).date()  

        date = pd.to_datetime(first_data).date()

        if file_date == date:
            os.chdir(csv_path)
            # 读取CSV文件中的数据
            df = pd.read_csv(filename, index_col = False)

            df['Time'] = pd.to_datetime(df['Time'],
                                        errors='coerce',
                                        format='%Y-%m-%d %H:%M:%S:%f')
            df = df.set_index('Time')

            # 根据时间段提取对应的数据，假设数据中的时间列为'Time'
            # df = df[(df['Time'] >= first_data) & (df['Time'] <= last_data)]
            df = df.loc[first_data : last_data]

            # convert object to float
            for i in list_raw:
                df[i] = df[i].astype(float)

            df.loc[df['Motor'] == 'NAN', 'Motor'] = np.nan
            df['Motor'] = df['Motor'].interpolate()
            df.loc[df['Brake'] == 'NAN', 'Brake'] = np.nan
            df['Brake'] = df['Brake'].interpolate()
            df.loc[df['Door'] == 'NAN', 'Door'] = np.nan
            df['Door'] = df['Door'].interpolate()
            df.loc[df['Motor'] == 'NAN', 'Motor'] = np.nan

            # calculate the abs velocity
            df['Velocity'] = np.abs(df['Distance'].diff(periods=20))

            df = df.reset_index(level = 0)

            return df
        
        # return None
        
    
def draw_extend(df, month, each_score, segID):
    fig_L =25
    fig_W = 15
    fontsize = 1.5
    linewidth = 2
    color_left = 'tab:blue'
    color_right = 'tab:red'

    length = len(df['Time'])
    each_score = round(each_score, 3)
    problem = 'brake abnormal'

    # df = df.set_index('Time')

    # df['Time'] = pd.to_datetime(df['Time'])

    duration = (df['Time'].iloc[-1] - df['Time'].iloc[0]).total_seconds()

    sns.set(rc={'figure.figsize': (fig_L, fig_W)})
    sns.set(font_scale=fontsize)
    fig, (ax1, ax3) = plt.subplots(2,1, sharex=True)
    lns1 = ax1.plot(df['Door'],
                    linestyle='-',
                    linewidth=linewidth,
                    color='#1F77B4',
                    label='Door')
    lns2 = ax1.plot(df['Brake'],
                    linestyle='-',
                    linewidth=linewidth,
                    color='#2C9F2C',
                    label='Brake')
    lns3 = ax1.plot(df['Safety'],
                    linestyle='-',
                    linewidth=linewidth,
                    color='#9467BD',
                    label='Safety')
    ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color_left)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color_left)
    ax1.set_ylim([0, 1.6])

    # instantiate a second axes that shares the same x-axis
    ax2 = ax1.twinx()
    lns4 = ax2.plot(df['Motor'], linestyle='-', linewidth=linewidth, color=color_right, label='Motor')
    ax2.grid(False)
    # we already handled the x-label with ax1
    ax2.set_ylabel('Motor Current (A)', color=color_right)
    ax2.tick_params(axis='y', labelcolor=color_right)
    ax2.set_ylim([0, 60])

    # Set x-axis major ticks to weekly interval, on Mondays
    # ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))

    # set all labels in one legend
    lns_upper = lns1 + lns2 + lns3 + lns4
    labs_upper = [l.get_label() for l in lns_upper]
    ax1.legend(lns_upper, labs_upper, ncol=4, loc='upper center')

    plt.title('QMH | '+month+' | Door | #' + str(segID) +' | '+
              str(df['Time'].iloc[0]) +'->' + str(df['Time'].iloc[-1])+
              ' | duration: '+str(duration)+'s | score: '+str(each_score)+' | problem: '+problem)


    lns5 = ax3.plot(df['Distance'], linestyle='-', linewidth=linewidth, color=color_left, label='Distance')
    ax3.grid(False)
    ax3.tick_params(axis='y', labelcolor=color_left)
    ax3.set_ylabel('Distance (m)', color=color_left)
    ax3.set_ylim([0, 30])

    ax3.set_xticks([0, 
                    0.125*length,
                    0.25*length,
                    0.375*length,
                    0.5*length,
                    0.625*length,
                    0.75*length,
                    0.875*length,
                    length])
    ax3.set_xticklabels([(df['Time'].iloc[0]).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.125*duration))).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.25*duration))).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.375*duration))).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.5*duration))).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.625*duration))).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.75*duration))).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.875*duration))).strftime('%H:%M:%S'),                                                  
                         (df['Time'].iloc[-1]).strftime('%H:%M:%S')])

    # otherwise the right y-label is slightly clipped
    fig.tight_layout()

    ax4 = ax3.twinx()  
    
    lns6 = ax4.plot(df['Velocity'], linestyle='-', linewidth=linewidth, color=color_right, label='Velocity')
    ax4.grid(False)


    ax4.set_ylabel('Velocity (m/s)', color=color_right)
    ax4.tick_params(axis='y', labelcolor=color_right)
    ax4.set_ylim([0, 1.5])


    lns_lower = lns5 + lns6
    labs_lower = [l.get_label() for l in lns_lower]
    ax4.legend(lns_lower, labs_lower, ncol=2, loc='upper center')


    os.chdir(save_path)
    plt.savefig('QMH_'+month + '_Brake_#' + str(segID))
    plt.close('all')


if __name__ == '__main__':
    csv_path = r'E:\QMH\L3\202301\data'
    month = '202301'
    save_path = r'E:\QMH\L3\202301\problem_brake'

    os.chdir(r'E:\QMH\L3\pro_Brake\data\pickle')
    doorseg_raw = pd.read_pickle('KF_QM_CarSegList_202301')

    seg_id = [5881, 6798, 6850, 6965, 6966, 6995, 6998, 7089, 7098, 7118, 7188, 7253, 7271, 7300, 7360, 7368, 7386, 7411, 7590, 8288, 8300, 8310, 8756, 20729]
    score = [130.7845, 137.55505, 138.72934, 133.62079, 133.06624, 135.8136, 139.21947, 139.55087, 140.19534, 136.99754, 135.32129, 146.46924, 134.51553, 135.77576, 136.15886, 139.50563, 133.55263, 137.77834, 133.5449, 137.65677, 139.65604, 135.96788, 132.6486, 152.9791]

    cnt = 0
    for segID in seg_id:
        seq = doorseg_raw[segID]
        each_score = score[cnt]
        # # 获取DataFrame中某一列非零项的个数
        # nonzero_count = len(seq[seq['Door'] > 0])

        if True:

        # if nonzero_count > len(seq) / 2:
            # 获取第一个数据
            first_data = seq['Time'].iloc[0]
            # 获取最后一个数据
            last_data = seq['Time'].iloc[-1]
            # 将first_data向前推迟30秒
            first_data = first_data - pd.Timedelta(seconds=30)
            # 将last_data向后推迟30秒
            last_data = last_data + pd.Timedelta(seconds=30)
            first_data = first_data.strftime('%Y-%m-%d %H:%M:%S')
            last_data = last_data.strftime('%Y-%m-%d %H:%M:%S')

            # first_data = '2023-05-03 13:41:38'
            # last_data = '2023-05-03 13:43:08'

            df = find_df(csv_path, first_data, last_data)

            draw_extend(df, month, each_score, segID)

        else:
            print(segID, 'error: unexpected NaN')

        cnt += 1