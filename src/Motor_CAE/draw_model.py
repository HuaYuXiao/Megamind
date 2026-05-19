from define import *


def get_score(model_version, month):
    os.chdir(signal_path)
    normal_name = f'normal_QMH_{lift}_Door_{month}.csv'
    normal = pd.read_csv(normal_name)

    os.chdir(model_path)
    ai_model = torch.load(f'{model_version}.pt')
    ai_model = ai_model.cuda()
    ai_model.eval()

    test_data = torch.FloatTensor(np.array(normal))
    test_iter = data.DataLoader(test_data, batch_size, shuffle=False, drop_last=True)

    whole_score = []
    for each_data in tqdm(test_iter):
        each_data = each_data.cuda()
        y_pred = ai_model(each_data)
        # 使用pad函数补零，在每个维度上分别补0个和1个
        output_size = y_pred.size(1)
        y_pred = F.pad(y_pred, (0, input_size - output_size))
        y_pred = y_pred.squeeze()

        for i in range(batch_size):
            s = criterion(each_data[i], y_pred[i]).cpu().detach().numpy()
            s = float(s)
            s = round(magnification*s, 2)

            if s < 20:
                whole_score.append(s)
            else:
                continue

    return whole_score


def draw_scatter(y_data, month):
    if month == 'all':
        plt.figure(figsize=(24, 8))

    # 绘制散点图，使用数据点的索引作为 x 轴值
    plt.scatter(range(len(y_data)), y_data, color='red', marker='o', s=2, alpha=0.5)

    plt.ylim(0, 8)
    # 计算平均分布的刻度位置
    num_points = len(y_data)
    step = num_points // 7
    x_positions = [i * step + step // 2 for i in range(7)]
    # 设置x轴刻度标签、位置和字体大小
    plt.xticks(x_positions, months)
    plt.ylabel('score')
    plt.title('Scatter Plot of '+month)
    
    os.chdir(scatter_path)
    plt.savefig(f'Scatter_{month}.png')
    plt.close('all')


def draw_KDE(y_data, month):
    mean = np.mean(y_data)
    mean = round(mean, 2)

    # 将 y 轴数据转换为 NumPy 数组
    y_array = np.array(y_data)

    percent5 = np.percentile(y_array, 5)
    percent5 = round(percent5, 2)
    percent25 = np.percentile(y_array, 25)
    percent25 = round(percent25, 2)
    median = np.percentile(y_array, 50)
    median = round(median, 2)
    percent75 = np.percentile(y_array, 75)
    percent75 = round(percent75, 2)
    percent95 = np.percentile(y_array, 95)
    percent95 = round(percent95, 2)

    # 使用高斯核密度估计
    kde = gaussian_kde(y_array)

    # 生成一系列 x 值，用于绘制曲线
    x_vals = np.linspace(min(y_array), max(y_array), 1000)

    # 计算每个 x 值的核密度估计值
    density_vals = kde(x_vals)

    # 绘制概率分布曲线
    plt.plot(x_vals, density_vals, color='red')

    plt.xlim(0, 5)
    plt.ylim(0, 1.5)
    plt.xlabel('score')
    plt.ylabel('Probability Density')
    plt.title('Probability Density Plot of '+month)
    plt.text(3.5, 1.4, f'   mean   = {str(mean)}')
    plt.text(3.5, 1.3, f'percent5  = {str(percent5)}')
    plt.text(3.5, 1.2, f'percent25 = {str(percent25)}')
    plt.text(3.5, 1.1, f'  median  = {str(median)}')
    plt.text(3.5, 1,   f'percent75 = {str(percent75)}')
    plt.text(3.5, 0.9, f'percent95 = {str(percent95)}')

    os.chdir(KDE_path)
    plt.savefig(f'KDE_{month}.png')
    plt.close('all')

    
def process(month):
    whole_score = get_score(model_version, month)
    draw_scatter(whole_score, month)
    draw_KDE(whole_score, month)

    return whole_score


if __name__ == '__main__':
    model_version = 'QMH_L3_door4_v5'
    all_score = []

    for each_month in months:
        print('处理中：'+each_month)
        whole_score = process(each_month)
        all_score += whole_score

    draw_scatter(all_score, 'all')
    draw_KDE(all_score, 'all')
    