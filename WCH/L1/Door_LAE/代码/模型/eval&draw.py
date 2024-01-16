from define import *


def get_data(month):
    os.chdir(signal_path)
    signal_name = f'信号_WCH_{lift}_Door_{month}.csv'
    signal = pd.read_csv(signal_name)

    os.chdir(index_path)
    index_name = f'序号_WCH_{lift}_Door_{month}.csv'
    index = pd.read_csv(index_name)
    index = index.values.tolist()

    return signal, index


def find_df(month, first_data, last_data):
    csv_path = fr'{rootPath}\{month}\rawcsv'
    file_list = os.listdir(csv_path)

    for filename in file_list:
        file_date = filename.replace(f"East Wing {lift}_", "").replace(".csv", "")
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

            # convert object to float
            for i in ['Motor', 'Brake', 'Safety', 'Door', 'Distance']:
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
                

def saveXlsx(month, abnormalScoreDict, timeList):
    # 检查文件是否已存在，如果存在则加载它
    if os.path.exists(os.path.join(result_path, result_name)):
        workbook = openpyxl.load_workbook(os.path.join(result_path, result_name))
    else:
        # 如果文件不存在，则创建一个新的Excel工作簿
        workbook = openpyxl.Workbook()

    worksheetMain = workbook['Sheet']
    # 检查工作表是否已存在，如果存在则获取它，否则创建一个新的工作表
    if month in workbook.sheetnames:
        worksheet = workbook[month]
    else:
        worksheet = workbook.create_sheet(title=month)

    # 写入数据到工作表的不同列
    for row, (index, score) in enumerate(abnormalScoreDict.items(), start=1):
        # 从timeList获取对应的时间
        timeValue = timeList[row - 1] if row - 1 < len(timeList) else None

        # 写入时间、index和score到不同列
        cell = worksheet.cell(row=row, column=1, value=timeValue)
        # 设置单元格的数字格式为'yyyy/mm/dd hh:mm:ss'
        cell.number_format = 'yyyy/mm/dd hh:mm:ss'
        worksheet.cell(row=row, column=2, value=index)
        worksheet.cell(row=row, column=3, value=score)

        # 获取worksheetMain中已有的行数
        rowMain = worksheetMain.max_row + row
        # 在worksheetMain中进行相同的写入操作
        cellMain = worksheetMain.cell(row=rowMain, column=1, value=timeValue)
        cellMain.number_format = 'yyyy/mm/dd hh:mm:ss'
        worksheetMain.cell(row=rowMain, column=2, value=index)
        worksheetMain.cell(row=rowMain, column=3, value=score)

    # 将worksheetMain的数据转换为DataFrame
    df = pd.DataFrame(worksheetMain.values)
    # 将第一列作为日期时间列进行排序
    df = df.sort_values(by=0)
    # 将排序后的数据写回到worksheetMain
    for r_idx, row in enumerate(df.values, 1):
        for c_idx, value in enumerate(row, 1):
            worksheetMain.cell(row=r_idx, column=c_idx, value=value)

    # 保存工作簿为一个xlsx文件
    os.chdir(result_path)
    workbook.save(result_name)


def draw_extend(df, month, segID, each_score):
    color_left = 'tab:blue'
    color_right = 'tab:red'

    fig, (ax1, ax3) = plt.subplots(2,1, sharex=True)

    lns1 = ax1.plot(df['Door'], color='#1F77B4', label='Door')
    lns2 = ax1.plot(df['Brake'], color='#2C9F2C', label='Brake')
    lns3 = ax1.plot(df['Safety'], color='#9467BD', label='Safety')

    ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color_left)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color_left)
    ax1.set_ylim([0, 0.5])

    # instantiate a second axes that shares the same x-axis
    ax2 = ax1.twinx()  
    
    lns4 = ax2.plot(df['Motor'], color=color_right, label='Motor')
    ax2.grid(False)
    # we already handled the x-label with ax1
    ax2.set_ylabel('Motor Current (A)', color=color_right)
    ax2.tick_params(axis='y', labelcolor=color_right)
    ax2.set_ylim([0, 50])

    # set all labels in one legend
    lns_upper = lns1 + lns2 + lns3 + lns4
    labs_upper = [l.get_label() for l in lns_upper]
    ax1.legend(lns_upper, labs_upper)

    this_date = str(df.index[0].date())
    plt.title(f'WCH_{lift}_Door #{segID} {this_date} {each_score}')

    lns5 = ax3.plot(df['Distance'], color=color_left, label='Distance')
    ax3.grid(False)
    ax3.tick_params(axis='y', labelcolor=color_left)
    ax3.set_ylabel('Distance (m)', color=color_left)
    ax3.set_ylim([0, 50])
    plt.xticks()

    ax4 = ax3.twinx()  
    
    lns6 = ax4.plot(df['Velocity'], color=color_right, label='Velocity')
    ax4.grid(False)

    ax4.set_ylabel('Velocity (m/s)', color=color_right)
    ax4.tick_params(axis='y', labelcolor=color_right)
    ax4.set_ylim([0, 1.8])
    lns_lower = lns5 + lns6
    labs_lower = [l.get_label() for l in lns_lower]
    ax4.legend(lns_lower, labs_lower)
    # otherwise the right y-label is slightly clipped
    fig.tight_layout()

    plt.savefig(f'WCH_{lift}_{month}_Door_#{segID}.jpg')
    plt.close('all')


def process(month, model_version):
    signal, index = get_data(month)

    os.chdir(model_path)
    ai_model = torch.load(model_version+'.pt')
    ai_model = ai_model.cuda()
    ai_model.eval()

    test_data = torch.FloatTensor(np.array(signal))
    test_iter = data.DataLoader(test_data, batch_size, shuffle=False, drop_last=True)

    whole_score = []

    k = 0
    for each_data in tqdm(test_iter):
        each_data = each_data.cuda()
        y_pred = ai_model(each_data)
        # 使用pad函数补零，在每个维度上分别补0个和1个
        outputSize = y_pred.size(1)
        y_pred = F.pad(y_pred, (0, input_size - outputSize))
        y_pred = y_pred.squeeze()

        for i in range(batch_size):
            s = criterion(each_data[i], y_pred[i]).cpu().detach().numpy()
            s = float(s)
            s = round(magnification*s, 2)

            whole_score.append(s)

            if s > abnormal_threshold:
                plt.figure()
                plt.plot(each_data[i].cpu().detach().numpy())
                plt.plot(y_pred[i].cpu().detach().numpy())
                plt.legend(['origin', 'reconstruct'])
                plt.xlabel(s)
                os.chdir(fr'{result_path}\{month}')
                plt.savefig('#' + str(k) + '.jpg')
                plt.close('all')

            k += 1

    abnormal_index = []
    score = []

    cnt = 0
    for each_score in whole_score:
        if each_score > abnormal_threshold:
            abnormal_index.append(index[cnt])
            score.append(each_score)
        cnt += 1

    abnormal_index = [item for sublist in abnormal_index for item in sublist]

    # 创建一个字典，整合 abnormal_index 和 score
    abnormalScoreDict = {}
    for idx, scr in zip(abnormal_index, score):
        abnormalScoreDict[idx] = scr

    print(len(abnormal_index), abnormalScoreDict)

    if len(abnormal_index):
        picklePath = fr'{rootPath}\{month}\pickle'
        os.chdir(picklePath)
        seg_raw = pd.read_pickle(f'{building}_{lift}_Door_{month}')

        timeList = []
        # 使用 for 循环遍历字典
        for each_id, each_score in tqdm(abnormalScoreDict.items()):
            each_seq = seg_raw[each_id]
            each_seq = each_seq.set_index('Time')
            timeList.append(each_seq.index[0])

            # 获取第一个数据，将first_data向前推迟30秒
            first_data = each_seq.index[0] - pd.Timedelta(seconds=10)
            # 获取最后一个数据，将last_data向后推迟30秒
            last_data = each_seq.index[-1] + pd.Timedelta(seconds=10)

            df = find_df(month, first_data, last_data)
            os.chdir(fr'{result_path}\{month}')
            draw_extend(df, month, each_id, each_score)

        try:
            saveXlsx(month, abnormalScoreDict, timeList)
        except TypeError as e:
            pass



if __name__ == '__main__':
    draw_flag = 0
    model_version = f'WCH_{lift}_Door2_v1'

    for month in months:
        print('处理中：', lift, month)
        process(month, model_version)
        