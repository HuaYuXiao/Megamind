import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import seaborn as sns
import warnings
from tqdm import trange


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

            df['Time'] = pd.to_datetime(df['Time'], errors='coerce', format='%Y-%m-%d %H:%M:%S:%f')
            df = df.set_index('Time')

            # 根据时间段提取对应的数据，数据中的时间列为'Time'
            df = df.loc[first_data : last_data]

            # convert object to float
            for i in ['Motor', 'Brake', 'Safety', 'Door', 'Resv-1', 'Resv-2', 'Resv-3', 'Distance']:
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
                
    
def draw_extend(df, month, segID, each_score=0, each_cnt=0):
    fig_L =25
    fig_W = 15
    fontsize = 1.5
    linewidth = 2
    color_left = 'tab:blue'
    color_right = 'tab:red'

    length = len(df['Time'])
    each_score = round(each_score, 3)
    problem = 'door stutter'

    duration = (df['Time'].iloc[-1] - df['Time'].iloc[0]).total_seconds()

    sns.set(rc={'figure.figsize': (fig_L, fig_W)})
    sns.set(font_scale=fontsize)
    fig, (ax1, ax3) = plt.subplots(2,1, sharex=True)

    lns1 = ax1.plot(df['Door'], linestyle='-', linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(df['Brake'], linestyle='-', linewidth=linewidth, color='#2C9F2C', label='Brake')
    lns3 = ax1.plot(df['Safety'], linestyle='-', linewidth=linewidth, color='#9467BD', label='Safety')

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
              ' | duration: '+str(duration)+'s | score: '+str(each_score)+' ,'+str(each_cnt)+' | problem: '+problem)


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
    plt.savefig('QMH_'+month + '_Door_#' + str(segID))
    plt.close('all')


if __name__ == '__main__':
    warnings.filterwarnings('ignore')

    month = '202210'
    csv_path = r'E:\QMH\L3\202210\rawcsv'
    save_path = r'E:\QMH\L3\202210\figure_reconstruct'

    os.chdir(r'E:\QMH\L3\pro_door_new\pickle')
    doorseg_raw = pd.read_pickle('QMH_L3_Door_202209')

    seg_id = [1649, 1821, 16929, 32548, 38564, 38564, 38564, 38564, 44142, 44442]
    score = [7.020179271697998, 5.953540802001953, 5.048769950866699, 4.221652984619141, 4.275505542755127, 4.273163795471191, 4.702120780944824, 4.559219837188721, 4.255370140075684, 4.712552547454834]
    # cnt = [0]
    
    for loop in trange(len(seg_id)):
        each_id = seg_id[loop]
        each_seq = doorseg_raw[each_id]
        each_score = score[loop]
        # each_cnt = cnt[loop]

        # 获取DataFrame中某一列非零项的个数
        nonzero_count = len(each_seq[each_seq['Door'] > 0])

        if nonzero_count > len(each_seq) / 2:
            # 获取第一个数据
            first_data = each_seq['Time'].iloc[0]
            # 获取最后一个数据
            last_data = each_seq['Time'].iloc[-1]

            # print('origin: ', first_data, last_data)

            # 将first_data向前推迟30秒
            first_data = first_data - pd.Timedelta(seconds=30)
            # 将last_data向后推迟30秒
            last_data = last_data + pd.Timedelta(seconds=30)

            first_data = first_data.strftime('%Y-%m-%d %H:%M:%S')
            last_data = last_data.strftime('%Y-%m-%d %H:%M:%S')

            df = find_df(csv_path, first_data, last_data)

            draw_extend(df, month, each_id, each_score)

        else:
            print(each_id, 'error: unexpected NaN')

        loop += 1