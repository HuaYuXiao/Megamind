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


def get_score(month, normal, df_index, omit_list):
    df_index = df_index.values.tolist()
    df_index = [item[0] for item in df_index]

    os.chdir(r'E:\QMH\L3\pro_Door\模型\v12')
    ai_model = torch.load('model_QMH_L3_door_v12.pt')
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

            if (k in omit_list):
                # 设置图像大小为12x5英寸
                plt.figure()

                plt.plot(each_data[i].cpu().detach().numpy())
                plt.plot(y_pred[i].cpu().detach().numpy())

                plt.title('#' + str(k) + ' ' + str(s))
                plt.legend(['origin', 'reconstruct'])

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
    for each_month in months:
        print('processing:', each_month)
        omit_list = get_omit(each_month)

        os.chdir(normal_path)
        normal_name = f'normal_QMH_L3_Door_{each_month}.csv'
        normal = pd.read_csv(normal_name)

        os.chdir(index_path)
        index_name = f'index_QMH_L3_Door_{each_month}.csv'
        df_index = pd.read_csv(index_name)

        score_omit = get_score(each_month, normal, df_index, omit_list)

