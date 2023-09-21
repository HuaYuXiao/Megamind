from define import *


def find_df(csv_path, first_data, last_data):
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

            return df
                
    
def draw_extend(df, month, segID, each_score=0, each_cnt=0):
    color_left = 'tab:blue'
    color_right = 'tab:red'

    fig, (ax1, ax3) = plt.subplots(2,1, sharex=True)

    lns1 = ax1.plot(df['Door'], color='#1F77B4', label='Door')
    lns2 = ax1.plot(df['Brake'], color='#2C9F2C', label='Brake')
    lns3 = ax1.plot(df['Safety'], color='#9467BD', label='Safety')

    ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color_left)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color_left)
    ax1.set_ylim([0, 1.6])

    # instantiate a second axes that shares the same x-axis
    ax2 = ax1.twinx()  
    
    lns4 = ax2.plot(df['Motor'], color=color_right, label='Motor')
    ax2.grid(False)
    # we already handled the x-label with ax1
    ax2.set_ylabel('Motor Current (A)', color=color_right)
    ax2.tick_params(axis='y', labelcolor=color_right)
    ax2.set_ylim([0, 60])

    # set all labels in one legend
    lns_upper = lns1 + lns2 + lns3 + lns4
    labs_upper = [l.get_label() for l in lns_upper]
    ax1.legend(lns_upper, labs_upper, ncol=4, loc='upper center')

    plt.title('QMH | '+month+' | Door | #' + str(segID) +' | score: '+str(each_score)+' ,'+str(each_cnt))

    lns5 = ax3.plot(df['Distance'], color=color_left, label='Distance')
    ax3.grid(False)
    ax3.tick_params(axis='y', labelcolor=color_left)
    ax3.set_ylabel('Distance (m)', color=color_left)
    ax3.set_ylim([0, 30])

    ax3.set_xticks()

    # otherwise the right y-label is slightly clipped
    fig.tight_layout()

    ax4 = ax3.twinx()  
    
    lns6 = ax4.plot(df['Velocity'], color=color_right, label='Velocity')
    ax4.grid(False)

    ax4.set_ylabel('Velocity (m/s)', color=color_right)
    ax4.tick_params(axis='y', labelcolor=color_right)
    ax4.set_ylim([0, 1.5])

    lns_lower = lns5 + lns6
    labs_lower = [l.get_label() for l in lns_lower]
    ax4.legend(lns_lower, labs_lower, ncol=2, loc='upper center')


    os.chdir(pt1_path)
    plt.savefig('QMH_'+month + '_Door_#' + str(segID))
    plt.close('all')


def read_dataset(dataset_raw):
    index = []
    score = []
    cnt = []

    for no in trange(len(dataset_raw)):
        seq = dataset_raw[no]
        seq = seq['Door']
        each_score, each_cnt = find_subseq(seq)
        if each_cnt > 0:
            index.append(no)
            score.append(each_score)
            cnt.append(each_cnt)

    print(index)
    print(score)

    return index, score


def find_subseq(seq):
    start = None
    length = 0
    each_score = 0.0
    each_cnt = 0

    for i, num in enumerate(seq):
        if threshold_lower <= num <= threshold_upper:
            if start is None:
                start = i
            length += 1
        else:
            if length >= threshold_length:
                end = start + length - 1
                duration = end - start
                each_score += duration
                each_cnt += 1
            start = None
            length = 0
    if length >= threshold_length:
        end = start + length - 1
        duration = end - start
        each_score += duration
        each_cnt += 1

    each_score /= 20.0
    each_score = round(each_score, 3)

    return each_score, each_cnt


def process(month):
    pickle_name = f'QMH_L3_Door_{month}'
    csv_path = fr'E:\QMH\L3\{month}\rawcsv'

    os.chdir(pickle_path)
    doorseg_raw = pd.read_pickle(pickle_name)
    abnormal_index, score = read_dataset(doorseg_raw)

    for loop in trange(len(abnormal_index)):
        each_id = abnormal_index[loop]
        each_seq = doorseg_raw[each_id]
        each_seq = each_seq.set_index('Time')
        each_score = score[loop]

        # 获取DataFrame中某一列非零项的个数
        nonzero_count = len(each_seq[each_seq['Door'] > 0])

        if nonzero_count > len(each_seq) / 2:
            # 获取第一个数据
            first_data = each_seq.index[0]
            # 将first_data向前推迟30秒
            first_data = first_data - pd.Timedelta(seconds=30)

            # 获取最后一个数据
            last_data = each_seq.index[-1]
            # 将last_data向后推迟30秒
            last_data = last_data + pd.Timedelta(seconds=30)

            df = find_df(csv_path, first_data, last_data)
            draw_extend(df, month, each_id, each_score)

        else:
            print(each_id, 'error: unexpected NaN')

        loop += 1


if __name__ == '__main__':
    for month in months:
        print('processing', month)
        process(month)
