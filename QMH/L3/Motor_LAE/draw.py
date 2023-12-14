from define import *


def find_df():
    csv_path = fr'E:\{bld}\{lift}\{month}\rawcsv'
    # 获取文件夹下所有文件列表
    file_list = os.listdir(csv_path)

    for filename in file_list:
        file_date = filename.replace(f"West Wing {lift}_", "").replace(".csv", "")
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

            for each in ['Motor', 'Brake', 'Safety', 'Door', 'Distance']:
                df.loc[df[each] == 'NAN', each] = np.nan
                # convert object to float
                df[each] = df[each].astype('float')
                # 使用插值方法来填充NaN值，可以选择不同的插值方法，例如线性插值
                df[each].interpolate(method='linear', inplace=True)

            # calculate the abs velocity
            df['Velocity'] = np.abs(df['Distance'].diff(periods=20))

            return df


def draw_extend(df):
    color_left = 'tab:blue'
    color_right = 'tab:red'

    fig, ax1 = plt.subplots(figsize=(12.8, 4.8))

    lns2 = ax1.plot(df['Brake'], color='#2C9F2C', label='Brake Coil')
    lns3 = ax1.plot(df['Safety'], color='#9467BD', label='Safety Circuit')
    lns1 = ax1.plot(df['Door'], color='#1F77B4', label='Door Mortor')

    ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color_left)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color_left)
    # ax1.set_ylim([0, 2])

    # instantiate a second axes that shares the same x-axis
    ax2 = ax1.twinx()
    lns4 = ax2.plot(df['Motor'], color=color_right, label='Traction Motor')
    ax2.grid(False)
    # we already handled the x-label with ax1
    ax2.set_ylabel('Motor Current (A)', color=color_right)
    ax2.tick_params(axis='y', labelcolor=color_right)
    # ax2.set_ylim([0, 40])

    # set all labels in one legend
    lns_upper = lns1 + lns2 + lns3 + lns4
    labs_upper = [l.get_label() for l in lns_upper]
    ax1.legend(lns_upper, labs_upper)
    plt.title(f'{bld} {lift} 2023-06-01')
    plt.xticks()
    # otherwise the right y-label is slightly clipped
    fig.tight_layout()

    save_path = fr'E:\{bld}\{lift}\{cpnt}_{mdTp}'
    # Save the list，如果输出文件夹不存在，则创建它
    chdir(save_path)
    plt.savefig(f'{bld}_{lift}_20230601.png')
    plt.close('all')


if __name__ == '__main__':
    first_data = '2023-06-01 01:50:03'
    last_data = '2023-06-01 01:51:08'
    month = '202306'
    df = find_df()
    draw_extend(df)
