from define import *


def get_abnormal(month):
    if month == '202301':
        abnormal_pt1 = [210, 4532, 6181, 6629, 6699, 6850, 9762, 11912, 12355, 23498, 25803, 27315, 29836, 30195, 33640, 35332, 38573, 44994, 45119, 47610, 51451, 51536, 53841]
    elif month == '202302':
        abnormal_pt1 = [756, 1319, 1616, 2842, 2843, 3108, 3113, 3153, 3183, 3184, 3206, 3207, 3216, 3220, 3226, 3228, 4759, 5220, 6201, 6216, 6428, 8710, 9084, 11322, 13619, 17634, 18781, 20081, 21303, 21328, 22736, 25655, 26202, 27311, 28233, 28326, 29686, 30888, 31434, 31591, 31770, 32074, 32354, 33552, 35562, 35911, 36507, 36677, 36847, 37716, 38018, 38071, 38077, 38410, 38552, 40646, 40934, 41650, 41771, 41797, 43282, 43284, 46218, 46261, 46262, 46453, 47105, 47801, 48713, 49212]
    elif month == '202303':
        abnormal_pt1 = [38, 39, 41, 286, 469, 503, 666, 717, 750, 813, 906, 907, 1021, 1022, 1032, 1070, 1130, 1138, 1192, 1525, 1526, 1626, 1758, 1760, 1802, 2081, 2216, 2236, 2466, 2526, 2590, 2596, 2619, 2648, 2661, 2731, 2755, 2757, 2785, 2834, 2878, 2927, 2962, 3160, 3227, 3826, 3945, 5152, 14668, 14897, 15246, 15318, 15420, 15457, 15620, 15849, 16350, 16761, 16768, 16787, 17333, 18643, 18670, 18678, 19189, 19225, 19310, 19347, 19357, 19429, 20050, 20191, 21991, 22539, 22652, 22653, 22712, 22725, 22789, 22824, 22873, 23028, 23060, 23774, 23826, 23878, 23963, 23964, 24237, 24290, 24291, 24398, 24407, 24412, 24616, 24683, 24783, 24789, 24791, 24827, 27820, 31078, 36394, 36395, 42566, 46181, 47653, 50067]
    elif month == '202304':
        abnormal_pt1 = []
    elif month == '202305':
        abnormal_pt1 = []

    return abnormal_pt1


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
        y_pred = F.pad(y_pred, (0, iptSz - output_size))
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
    model_version = 'QMH_L3_Brake_v6'

    threshold_list = [2.75, 3, 3.25, 3.5, 3.75]

    for abnormal_threshold in threshold_list:
        print('异常阈值 =', abnormal_threshold)

        matrix_pt1 = np.zeros((2, 2))
        matrix_all = np.zeros((2, 2))

        for each_month in months:
            abnormal_pt1 = get_abnormal(each_month)

            os.chdir(signal_path)
            normal_name = f'normal_QMH_L3_Door_{each_month}.csv'
            normal = pd.read_csv(normal_name)

            os.chdir(index_path)
            index_name = f'index_QMH_L3_Door_{each_month}.csv'
            index = pd.read_csv(index_name)

            abnomal_evaluate = get_score(model_version, normal, index)

            each_matrix_pt1 = get_matrix(abnormal_pt1, abnomal_evaluate)

            matrix_pt1 += each_matrix_pt1

        matrix_pt1[1, 0] = 233-matrix_pt1[0, 0]
        matrix_pt1[1, 1] = 339785-matrix_pt1[0, 0]-matrix_pt1[0, 1]-matrix_pt1[1, 0]
        # 转换为整数类型的矩阵
        matrix_pt1 = matrix_pt1.astype(int)
        print_matrix(matrix_pt1)
