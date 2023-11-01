from define import *


def get_score(model_version, normal, index):
    index = index.values.tolist()

    os.chdir(model_path)
    ai_model = torch.load(f'{model_version}.pt')
    ai_model = ai_model.cuda()
    ai_model.eval()

    test_data = torch.FloatTensor(np.array(normal))
    test_iter = data.DataLoader(test_data, batch_size, shuffle=False, drop_last=True)

    whole_score = []

    k = 0
    for each_data in test_iter:
        each_data = each_data.cuda()
        y_pred = ai_model(each_data)
        # 使用pad函数补零，在每个维度上分别补0个和1个
        output_size = y_pred.size(1)
        y_pred = F.pad(y_pred, (0, input_size - output_size))
        y_pred = y_pred.squeeze()

        for i in range(batch_size):
            k += 1
            s = criterion(each_data[i], y_pred[i]).cpu().detach().numpy()
            s = float(s)
            s = round(magnification*s, 2)

            whole_score.append(s)

    abnormal_index = []

    cnt = 0
    for each_score in whole_score:
        if each_score > abnormal_threshold:
            abnormal_index.append(index[cnt])
        cnt += 1

    abnormal_index = [item for sublist in abnormal_index for item in sublist]

    # 使用 set 来去除重复的值，并将其转换回列表
    abnormal_evaluate = list(set(abnormal_index))

    return abnormal_evaluate


def get_matrix(abnormal_actual, abnormal_evaluate):
    # 将列表转换为集合
    set_actual = set(abnormal_actual)
    set_evaluate = set(abnormal_evaluate)

    # 正确
    common_elements = set_actual.intersection(set_evaluate)
    AF_PF = len(common_elements)

    # # 漏判
    # unique_to_actual = set_actual.difference(set_evaluate)
    # AF_PT = len(unique_to_actual)

    # 错判
    unique_to_evaluate = set_evaluate.difference(set_actual)
    AT_PF = len(unique_to_evaluate)

    matrix = [[AF_PF, AT_PF], [0, 0]]

    matrix = np.array(matrix)

    return matrix


def print_matrix(matrix):
    # 使用星号(*)来展开列表元素，不包括外部的括号
    for row in matrix:
        print(*row)

    precesie = matrix[0, 0]/(matrix[0, 0]+matrix[0, 1])
    precesie = round(precesie*100, 1)

    recall = matrix[0, 0]/(matrix[0, 0]+matrix[1, 0])
    recall = round(recall*100, 1)

    F1 = 2/(1/precesie+1/recall)
    F1 = round(F1, 1)

    print(f'Precise={precesie}%, Recall={recall}%, F1value={F1}%')


if __name__ == '__main__':
    model_version = 'QMH_L3_door4_v5'

    threshold_list = [2.75, 3, 3.25, 3.5, 3.75]

    for abnormal_threshold in threshold_list:
        print('异常阈值 =', abnormal_threshold)

        matrix_pt1 = np.zeros((2, 2))
        matrix_all = np.zeros((2, 2))

        for each_month in months:
            abnormal_pt1, abnormal_all, _ = get_abnormal(each_month)

            os.chdir(signal_path)
            normal_name = f'normal_QMH_L3_Door_{each_month}.csv'
            normal = pd.read_csv(normal_name)

            os.chdir(index_path)
            index_name = f'index_QMH_L3_Door_{each_month}.csv'
            index = pd.read_csv(index_name)

            abnomal_evaluate = get_score(model_version, normal, index)

            each_matrix_pt1 = get_matrix(abnormal_pt1, abnomal_evaluate)

            each_matrix_all = get_matrix(abnormal_all, abnomal_evaluate)

            matrix_pt1 += each_matrix_pt1
            matrix_all += each_matrix_all

        matrix_pt1[1, 0] = 233-matrix_pt1[0, 0]
        matrix_pt1[1, 1] = 339785-matrix_pt1[0, 0]-matrix_pt1[0, 1]-matrix_pt1[1, 0]
        # 转换为整数类型的矩阵
        matrix_pt1 = matrix_pt1.astype(int)
        print_matrix(matrix_pt1)

        matrix_all[1, 0] = 2357-matrix_all[0, 0]
        matrix_all[1, 1] = 339785-matrix_all[0, 0]-matrix_all[0, 1]-matrix_all[1, 0]
        # 转换为整数类型的矩阵
        matrix_all = matrix_all.astype(int)
        print_matrix(matrix_all)

        matrix_mix = np.zeros((2, 2))
        matrix_mix[0, 1] = matrix_all[0, 1]
        matrix_mix[1, 0] = matrix_pt1[1, 0]
        matrix_mix[0, 0] = 2357-matrix_mix[1, 0]
        matrix_mix[1, 1] = 339785-matrix_mix[0, 0]-matrix_mix[0, 1]-matrix_mix[1, 0]
        # 转换为整数类型的矩阵
        matrix_mix = matrix_mix.astype(int)
        print_matrix(matrix_mix)
