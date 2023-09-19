from define import *


def get_omit(month):
    if month == '202209':
        omit_list = []
    elif month == '202210':
        omit_list = [2914,11403]
    elif month == '202211':
        omit_list = [38403,39496]
    elif month == '202212':
        omit_list = [3730,7266,43262,45206]
    elif month == '202301':
        omit_list = [210,4532,6699,6850,9762,25803,29836,35332,38573,44994,45119,47610]
    elif month == '202302':
        omit_list = [1616,3108,3153,3183,3206,3220,9084,13619,22736,27311,31434,32074,35562,35911,36507,37716,40646,40934,41650,49212,43284]
    elif month == '202303':
        omit_list = [1138,2216,3227,5152,15318,22789,24398,42566,46181,47653,50067,15318]

    print(omit_list)

    return omit_list


def save_csv(file_name, normal, index):
    # 将数据保存到csv文件中
    normal = pd.DataFrame(normal)
    # 将NaN值替换为0
    normal.fillna(0, inplace=True)
    os.chdir(normal_path)
    normal.to_csv('omit_normal_'+file_name+'.csv', index=False)
    print('normal saved')

    index = pd.DataFrame(index)
    os.chdir(index_path)
    index.to_csv('omit_index_'+file_name+'.csv', index=False)
    print('index saved')


def make_data(month):
    # 改变当前工作目录到指定的路径
    os.chdir(pickle_path)
    file_name = f'QMH_L3_Door_{month}'
    dataset_raw = pd.read_pickle(file_name)
    omit_list = get_omit(month)

    normal = []
    index = []

    for i in trange(len(dataset_raw)):
        # 检查该样本是否为异常，如果正常则跳过
        if i not in omit_list:
            continue

        seq = dataset_raw[i]
        test_seq = seq['Door']

        if len(test_seq) <= window_size:
            # 过滤小电流无效样本
            if max(test_seq) < threshold_max:
                continue

            normalize = test_seq.copy()
            if not isinstance(test_seq, list):
                test_seq = test_seq.tolist()
            if not isinstance(normalize, list):
                normalize = normalize.tolist()
            # 计算需要补充的0的数量
            padding_length = input_size - len(test_seq)
            normalize.extend([0] * padding_length)

            normal += normalize
            index.append(i)

        if len(test_seq) > window_size:
            for j in range(0, len(test_seq), window_size):
                sub_no = int(j/window_size)
                sub_seq = test_seq[j:j + window_size]

                # 过滤小电流无效样本
                if max(sub_seq) < threshold_max:
                    continue

                normalize = sub_seq.copy()
                if not isinstance(test_seq, list):
                    test_seq = test_seq.tolist()
                if not isinstance(normalize, list):
                    normalize = normalize.tolist()
                # 计算需要补充的0的数量
                padding_length = input_size - len(sub_seq)
                normalize.extend([0] * padding_length)

                normal += normalize
                index.append(i)

    normal = np.array(normal)
    normal = np.reshape(normal, (-1, input_size))

    save_csv(file_name, normal, index)


def get_score(month, normal, df_index, omit_list):
    df_index = df_index.values.tolist()
    df_index = [item[0] for item in df_index]

    os.chdir(r'E:\QMH\L3\pro_Door\模型\v14')
    ai_model = torch.load('QMH_L3_door_v14.pt')
    ai_model = ai_model.cuda()
    ai_model.eval()

    test_data = torch.FloatTensor(np.array(normal))
    test_iter = data.DataLoader(test_data, batch_size, shuffle=False, drop_last=True)

    whole_score = []

    k = -1
    for each_data in test_iter:
        each_data = each_data.cuda()
        y_pred = ai_model(each_data)
        y_pred = y_pred.squeeze()

        for i in range(batch_size):
            k += 1
            s = criterion(each_data[i], y_pred[i]).cpu().detach().numpy()
            s = float(s)
            s = round(s, 3)

            if True:
                # 设置图像大小为12x5英寸
                plt.figure()

                plt.plot(each_data[i].cpu().detach().numpy())
                plt.plot(y_pred[i].cpu().detach().numpy())

                plt.title('#' + str(k) + ' ' + str(s))
                plt.legend(['原始', '重构'])

                os.chdir(omit_path)
                plt.savefig(month+' #' + str(k) + '.png')
                plt.close()

            whole_score.append(s)

    score_omit = []

    for each_value in omit_list:
        num = df_index.index(each_value)
        score_omit.append(whole_score[num])

    print(score_omit)

    return score_omit


if __name__ == '__main__':
    for month in months:
        print('processing:', month)
        omit_list = get_omit(month)
        make_data(month)

        try:
            os.chdir(normal_path)
            normal_name = f'omit_normal_QMH_L3_Door_{month}.csv'
            normal = pd.read_csv(normal_name)

            os.chdir(index_path)
            index_name = f'omit_index_QMH_L3_Door_{month}.csv'
            index = pd.read_csv(index_name)

            score_omit = get_score(month, normal, index, omit_list)
        except:
            continue
