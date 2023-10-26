from define import *


def get_score(month):
    mdNm = f'{bld}_{lift}_{cpnt}_{mdTp}_{mdVs}'

    os.chdir(signal_path)
    normal_name = f'信号_{bld}_{lift}_{cpnt}_{month}.csv'
    normal = pd.read_csv(normal_name)

    mdPs = f'{model_path}\{mdVs}'   
    os.chdir(mdPs)
    model = torch.load(f'{mdNm}.pt')
    model = model.cuda()
    model.eval()

    test_data = torch.FloatTensor(np.array(normal))
    test_iter = data.DataLoader(test_data, batch_size, shuffle=False, drop_last=True)

    whole_score = []
    for each_data in tqdm(test_iter):
        each_data = each_data.cuda()
        y_pred, mu, logvar = model(each_data)
        # 使用pad函数补零，在每个维度上分别补0个和1个
        output_size = y_pred.size(1)
        y_pred = F.pad(y_pred, (0, input_dim - output_size))
        y_pred = y_pred.squeeze()

        for i in range(batch_size):
            s = vae_loss(y_pred[i], each_data[i], mu[i], logvar[i]).cpu().detach().numpy()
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

    # plt.ylim(0, 5)
    # 计算平均分布的刻度位置
    num_points = len(y_data)
    step = num_points // 6
    x_positions = [i * step + step // 2 for i in range(6)]
    # 设置x轴刻度标签、位置和字体大小
    plt.xticks(x_positions, months)
    plt.ylabel('score')
    plt.title('Scatter Plot of '+month)
    
    chdir(scatter_path)
    plt.savefig(f'Scatter_{month}.png')
    plt.close('all')


def draw_KDE(y_data, month):
    # 将 y 轴数据转换为 NumPy 数组
    y_array = np.array(y_data)

    # 使用高斯核密度估计
    kde = gaussian_kde(y_array)

    # 生成一系列 x 值，用于绘制曲线
    x_vals = np.linspace(min(y_array), max(y_array), 1000)

    # 计算每个 x 值的核密度估计值
    density_vals = kde(x_vals)

    # 绘制概率分布曲线
    plt.plot(x_vals, density_vals, color='red')

    plt.xlabel('score')
    plt.ylabel('Probability Density')
    plt.title('Probability Density Plot of '+month)

    chdir(KDE_path)
    plt.savefig(f'KDE_{month}.png')
    plt.close('all')

    
def process(month):
    whole_score = get_score(month)
    draw_scatter(whole_score, month)
    draw_KDE(whole_score, month)

    return whole_score


if __name__ == '__main__':
    mdVs = 'v1'
    all_score = []

    for each_month in months:
        print('处理中：', bld, lift, each_month)
        whole_score = process(each_month)
        all_score += whole_score

    draw_scatter(all_score, 'all')
    draw_KDE(all_score, 'all')
    