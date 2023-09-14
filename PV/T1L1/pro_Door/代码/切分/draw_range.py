from define import *


def find_df(csv_path, first_data, last_data):
    # 获取文件夹下所有文件列表
    file_list = os.listdir(csv_path)

    for filename in file_list:
        file_date = filename.replace("PV Tower 1 L1_", "").replace(".csv", "")
        # 转换为日期格式
        file_date = pd.to_datetime(file_date).date()  

        date = pd.to_datetime(first_data).date()

        if file_date == date:
            os.chdir(csv_path)
            # 读取CSV文件中的数据
            df = pd.read_csv(filename, index_col = False)

            df = df[['Time', 'Motor', 'Brake', 'Safety', 'Door', 'Distance']]
            df['Time'] = pd.to_datetime(df['Time'], errors='coerce', format='%Y-%m-%d %H:%M:%S:%f')
            df = df.set_index('Time')

            # 根据时间段提取对应的数据，数据中的时间列为'Time'
            df = df.loc[first_data : last_data]

            df.loc[df['Motor'] == 'NAN', 'Motor'] = np.nan
            df['Motor'] = df['Motor'].interpolate()
            df.loc[df['Brake'] == 'NAN', 'Brake'] = np.nan
            df['Brake'] = df['Brake'].interpolate()
            df.loc[df['Door'] == 'NAN', 'Door'] = np.nan
            df['Door'] = df['Door'].interpolate()
            df.loc[df['Motor'] == 'NAN', 'Motor'] = np.nan

            # convert object to float
            for i in ['Motor', 'Brake', 'Safety', 'Door', 'Distance']:
                df[i] = df[i].astype(float)

            # calculate the abs velocity
            df['Velocity'] = np.abs(df['Distance'].diff(periods=20))

            df = df.reset_index(level=0)

            return df
                

# 定义时间间隔为10分钟的函数
def time_intervals(start_time, end_time, interval_minutes):
    current_time = start_time
    while current_time <= end_time:
        yield current_time
        current_time += timedelta(minutes=interval_minutes)


def draw_extend(df, save_path):
    color_left = 'tab:blue'
    color_right = 'tab:red'

    length = len(df['Time'])
    duration = length/20
    # duration = (df['Time'].iloc[-1] - df['Time'].iloc[0]).total_seconds()

    sns.set(rc={'figure.figsize': (25, 15)})
    sns.set(font_scale=1.5)
    fig, (ax1, ax3) = plt.subplots(2,1, sharex=True)

    lns1 = ax1.plot(df['Door'], linestyle='-', linewidth=2, color='#1F77B4', label='Door')
    lns2 = ax1.plot(df['Brake'], linestyle='-', linewidth=2, color='#2C9F2C', label='Brake')
    lns3 = ax1.plot(df['Safety'], linestyle='-', linewidth=2, color='#9467BD', label='Safety')

    ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color_left)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color_left)
    ax1.set_ylim([0, 0.8])

    # instantiate a second axes that shares the same x-axis
    ax2 = ax1.twinx()  
    
    lns4 = ax2.plot(df['Motor'], linestyle='-', linewidth=2, color=color_right, label='Motor')
    ax2.grid(False)
    # we already handled the x-label with ax1
    ax2.set_ylabel('Motor Current (A)', color=color_right)
    ax2.tick_params(axis='y', labelcolor=color_right)
    ax2.set_ylim([0, 30])

    # set all labels in one legend
    lns_upper = lns1 + lns2 + lns3 + lns4
    labs_upper = [l.get_label() for l in lns_upper]
    ax1.legend(lns_upper, labs_upper)

    plt.title('PV | T1L1 | '+str(df['Time'].iloc[0]) +'->' + str(df['Time'].iloc[-1]))

    lns5 = ax3.plot(df['Distance'], linestyle='-', linewidth=2, color=color_left, label='Distance')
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
    
    lns6 = ax4.plot(df['Velocity'], linestyle='-', linewidth=2, color=color_right, label='Velocity')
    ax4.grid(False)

    ax4.set_ylabel('Velocity (m/s)', color=color_right)
    ax4.tick_params(axis='y', labelcolor=color_right)
    ax4.set_ylim([0, 2])

    lns_lower = lns5 + lns6
    labs_lower = [l.get_label() for l in lns_lower]
    ax4.legend(lns_lower, labs_lower)

    os.chdir(save_path)
    time_name = df['Time'].iloc[0]
    time_name = str(time_name)
    # 去除所有非数字字符
    fig_name = ''.join(filter(str.isdigit, time_name))
    plt.savefig('PV T1L1 '+fig_name+'.png')
    plt.close('all')


def process(month, first_data, last_data):
    csv_path = fr'E:\PV\T1L1\{month}\rawcsv'
    save_path = fr'E:\PV\T1L1\{month}\fig_door'

    first_data = pd.to_datetime(first_data, format='%Y-%m-%d %H:%M:%S')
    last_data = pd.to_datetime(last_data, format='%Y-%m-%d %H:%M:%S')

    # 遍历时间范围内的每个30秒时间段，并调用 process 函数
    current_time = first_data
    while current_time < last_data:
        time_slot_start = current_time
        time_slot_end = time_slot_start + timedelta(seconds=interval_seconds)

        # 调用 find_df 和 draw_extend 函数
        df = find_df(csv_path, time_slot_start.strftime('%Y-%m-%d %H:%M:%S'),
                     time_slot_end.strftime('%Y-%m-%d %H:%M:%S'))
        draw_extend(df, save_path)

        # 推移时间段至下一个30秒
        current_time += timedelta(seconds=interval_seconds)


if __name__ == '__main__':
    month = '202307'
    first_data = '2023-07-06 18:48:00'
    last_data = '2023-07-06 19:18:30'

    process(month, first_data, last_data)