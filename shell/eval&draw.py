from define import *


def find_df(month, first_data, last_data):
    csv_path = fr'E:\{bld}\{lift}\{month}\rawcsv'
    # 获取文件夹下所有文件列表
    file_list = os.listdir(csv_path)

    for filename in file_list:
        file_date = filename.replace(f"Lift No.1_", "").replace(".csv", "")
        # 转换为日期格式
        file_date = pd.to_datetime(file_date).date()

        date = pd.to_datetime(first_data).date()

        if file_date == date:
            os.chdir(csv_path)
            # 读取CSV文件中的数据
            df = pd.read_csv(filename, index_col=False)

            df = df[['Time', 'Motor', 'Brake', 'Safety', 'Door', 'Distance']]
            df['Time'] = pd.to_datetime(df['Time'], errors='coerce', format='%Y-%m-%d %H:%M:%S:%f')
            df = df.set_index('Time')
            # 根据时间段提取对应的数据，数据中的时间列为'Time'
            df = df.loc[first_data: last_data]

            # convert object to float
            for i in ['Motor', 'Brake', 'Safety', 'Door', 'Distance']:
                df[i] = df[i].astype(float)

            # calculate the abs velocity
            df['Velocity'] = np.abs(df['Distance'].diff(periods=20))

            return df


def save_xlsx(month, abnormal_score_dict):
    # 检查文件是否已存在，如果存在则加载它
    if os.path.exists(os.path.join(result_path, result_name)):
        workbook = openpyxl.load_workbook(os.path.join(result_path, result_name))
    else:
        # 如果文件不存在，则创建一个新的Excel工作簿
        workbook = openpyxl.Workbook()

    # 检查工作表是否已存在，如果存在则获取它，否则创建一个新的工作表
    if month in workbook.sheetnames:
        worksheet = workbook[month]
    else:
        worksheet = workbook.create_sheet(title=month)

    # 写入字典数据到工作表的不同列
    for row, (index, score) in enumerate(abnormal_score_dict.items(), start=1):
        worksheet.cell(row=row, column=1, value=index)
        worksheet.cell(row=row, column=2, value=score)

    # 保存工作簿为一个xlsx文件
    os.chdir(result_path)
    workbook.save(result_name)


def draw_extend(df, month, segID, each_score):
    fig, ax1 = plt.subplots(figsize=(25.6, 9.6))

    lns2 = ax1.plot(df['Brake'], color='#2C9F2C', label='Brake')
    lns3 = ax1.plot(df['Safety'], color='#9467BD', label='Safety')
    lns1 = ax1.plot(df['Door'], color='#1F77B4', label='Door',linewidth=4)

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
    ax2.set_ylim([0, 60])

    # set all labels in one legend
    lns_upper = lns1 + lns2 + lns3 + lns4
    labs_upper = [l.get_label() for l in lns_upper]
    ax1.legend(lns_upper, labs_upper)
    plt.title(f'{bld} | {month} | Door | #{segID} | {each_score}')
    plt.xticks()
    # otherwise the right y-label is slightly clipped
    fig.tight_layout()

    save_path = fr'E:\{bld}\{lift}\Door_CAE\结果\AI\{month}'
    # Save the list，如果输出文件夹不存在，则创建它
    if not os.path.exists(save_path):
        os.makedirs(save_path)
    os.chdir(save_path)
    plt.savefig(f'{bld}_{month}_Door_#{segID}.png')
    plt.close('all')


def process(month):
    os.chdir(signal_path)
    normal_name = f'信号_{bld}_{lift}_Door_{month}.csv'
    normal = pd.read_csv(normal_name)

    os.chdir(index_path)
    index_name = f'序号_{bld}_{lift}_Door_{month}.csv'
    index = pd.read_csv(index_name)
    index = index.values.tolist()

    os.chdir(f'{model_path}\{mdVs}')
    model_name = f'{bld}_{lift}_Door_{mdVs}.pt'
    model = torch.load(model_name)
    model = model.cuda()
    model.eval()

    test_data = torch.FloatTensor(np.array(normal))
    test_iter = data.DataLoader(test_data, batch_size, shuffle=False, drop_last=True)

    whole_score = []

    k = 0
    for each_data in tqdm(test_iter):
        each_data = each_data.cuda()
        y_pred = model(each_data)
        # 使用pad函数补零，在每个维度上分别补0个和1个
        output_size = y_pred.size(1)
        y_pred = F.pad(y_pred, (0, input_size - output_size))
        y_pred = y_pred.squeeze()

        for i in range(batch_size):
            s = criterion(each_data[i], y_pred[i]).cpu().detach().numpy()
            s = float(s)
            s = round(magnification*s, 2)

            whole_score.append(s)

            save_path = fr'E:\{bld}\{lift}\Door_CAE\结果\AI\{month}'
            if s > abnormal_threshold:
                plt.figure()  # 设置图像大小为12x5英寸

                plt.plot(each_data[i].cpu().detach().numpy())
                plt.plot(y_pred[i].cpu().detach().numpy())

                plt.title('brake')
                plt.legend(['origin', 'reconstruct'])
                plt.xlabel(s)

                os.chdir(save_path)
                plt.savefig('#' + str(k) + '.jpg')
                plt.close()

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
    abnormal_score_dict = {}
    for idx, scr in zip(abnormal_index, score):
        abnormal_score_dict[idx] = scr

    print(len(abnormal_index), abnormal_score_dict)
    save_xlsx(month, abnormal_score_dict)

    pickle_path = fr'E:\{bld}\{lift}\{month}\pickle'
    os.chdir(pickle_path)
    doorseg_raw = pd.read_pickle(f'{bld}_{lift}_Door_{month}')
    # 使用 for 循环遍历字典
    for each_id, each_score in abnormal_score_dict.items():
        each_seq = doorseg_raw[each_id]
        each_seq = each_seq.set_index('Time')

        # 获取第一个数据，将first_data向前推迟30秒
        first_data = each_seq.index[0] - pd.Timedelta(seconds=30)
        # 获取最后一个数据，将last_data向后推迟30秒
        last_data = each_seq.index[-1] + pd.Timedelta(seconds=30)
        df = find_df(month, first_data, last_data)
        draw_extend(df, month, each_id, each_score)


if __name__ == '__main__':
    mdVs = 'v5'

    for month in months:
        print('处理中：', month)
        process(month)
