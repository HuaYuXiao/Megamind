import sys
sys.path.insert(0, 'D:\Github\A-Novel-Self-supervised-Approach-for-Anomaly-Detection-of-Lifts-Based-on-LTSM-Autoencoder\WCH\L9\Door_CAE\代码')
from define import *


def find_df(month, first_data, last_data):
    csvPath = fr'E:\{building}\{lift}\{month}\rawcsv'
    # 获取文件夹下所有文件列表
    file_list = os.listdir(csvPath)

    for filename in file_list:
        file_date = filename.replace(f"West Wing L9_", "").replace(".csv", "")
        # 转换为日期格式
        file_date = pd.to_datetime(file_date).date()

        date = pd.to_datetime(first_data).date()

        if file_date == date:
            os.chdir(csvPath)
            # 读取CSV文件中的数据
            df = pd.read_csv(filename, index_col=False)

            df = df[['Time', 'Motor', 'Brake', 'Door', 'Distance']]
            df['Time'] = pd.to_datetime(df['Time'], errors='coerce', format='%Y-%m-%d %H:%M:%S:%f')
            df = df.set_index('Time')
            # 根据时间段提取对应的数据，数据中的时间列为'Time'
            df = df.loc[first_data: last_data]

            # convert object to float
            for i in ['Motor', 'Brake', 'Door', 'Distance']:
                df[i] = df[i].astype(float)
            # calculate the abs velocity
            df['Velocity'] = np.abs(df['Distance'].diff(periods=20))
            # 在原地将 NaN 替换为零
            df.fillna(0, inplace=True)
            # 将信号列的数据保留2位小数
            for i in ['Motor', 'Brake', 'Door', 'Distance', 'Velocity']:
                df[i] = df[i].round(3)

            return df


def saveXlsx(month, abnormalScoreDict, timeList):
    # 检查文件是否已存在，如果存在则加载它
    if os.path.exists(os.path.join(resultPath, resultName)):
        workbook = openpyxl.load_workbook(os.path.join(resultPath, resultName))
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
    os.chdir(resultPath)
    workbook.save(resultName)


def main(month):
    os.chdir(signalPath)
    normal_name = f'信号_{modelName}_{month}.csv'
    normal = pd.read_csv(normal_name)

    os.chdir(indexPath)
    index_name = f'序号_{modelName}_{month}.csv'
    index = pd.read_csv(index_name)
    index = index.values.tolist()

    os.chdir(fr'{modelPath}\{mdVs}')
    model_name = f'{modelName}_{mdVs}.pt'
    model = torch.load(model_name)
    model = model.cuda()
    model.eval()

    test_data = torch.FloatTensor(np.array(normal))
    test_iter = data.DataLoader(test_data, batchSize, shuffle=False, drop_last=True)

    whole_score = []

    k = 0
    for each_data in tqdm(test_iter):
        each_data = each_data.cuda()
        y_pred = model(each_data)
        # 使用pad函数补零，在每个维度上分别补0个和1个
        outputSize = y_pred.size(1)
        y_pred = F.pad(y_pred, (0, inputSize - outputSize))
        y_pred = y_pred.squeeze()

        for i in range(batchSize):
            s = nn.MSELoss(reduction='mean')(each_data[i], y_pred[i]).cpu().detach().numpy()
            s = float(s)
            s = round(magnification*s, 2)

            whole_score.append(s)

            if s > thresAbnormal:
                plt.figure()  # 设置图像大小为12x5英寸

                plt.plot(each_data[i].cpu().detach().numpy())
                plt.plot(y_pred[i].cpu().detach().numpy())

                plt.legend(['origin', 'reconstruct'])
                plt.xlabel(s)

                chdir(fr'{resultPath}\{month}')
                plt.savefig('#' + str(k) + '.jpg')
                plt.close('all')

            k += 1

    abnormal_index = []
    score = []

    cnt = 0
    for each_score in whole_score:
        if each_score > thresAbnormal:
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
        picklePath = fr'E:\{building}\{lift}\{month}\pickle'
        os.chdir(picklePath)
        seg_raw = pd.read_pickle(f'{pklName}_{month}.pkl')

        timeList = []
        # 使用 for 循环遍历字典
        for each_id, each_score in abnormalScoreDict.items():
            each_seq = seg_raw[each_id]
            each_seq = each_seq.set_index('Time')
            timeList.append(each_seq.index[0])

            # 获取第一个数据，将first_data向前推迟30秒
            first_data = each_seq.index[0] - pd.Timedelta(seconds=30)
            # 获取最后一个数据，将last_data向后推迟30秒
            last_data = each_seq.index[-1] + pd.Timedelta(seconds=30)
            df = find_df(month, first_data, last_data)
            chdir(fr'{resultPath}\{month}')
            plot(df, cpnt, month, each_id, each_score)

        saveXlsx(month, abnormalScoreDict, timeList)


if __name__ == '__main__':
    mdVs = 'v1'

    for month in monthsTest:
        print('处理中：', building, lift, month)
        main(month)
