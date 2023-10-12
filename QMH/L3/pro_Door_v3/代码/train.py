from define import *


def pre_data():
    os.chdir(feature_path)
    # 定义CSV文件列表
    csv_files = ['door_feature_202209.csv']

    # 初始化一个空的DataFrame列表
    data_frames = []

    # 遍历CSV文件列表，加载数据并存储在DataFrame列表中
    for file in csv_files:
        data = pd.read_csv(file)
        data_frames.append(data)

    # 合并DataFrame列表中的数据
    data = pd.concat(data_frames, ignore_index=True)

    # 选择要归一化的列（第2到6列）
    columns_to_normalize = data.columns[1:6]

    # 创建一个空的DataFrame用于存储归一化后的数据
    normalized_data = pd.DataFrame()

    # 分别对每一列进行归一化
    scaler = MinMaxScaler()
    for column in columns_to_normalize:
        # 将列数据转换为二维数组
        column_data = data[column].values.reshape(-1, 1)
        normalized_column = scaler.fit_transform(column_data)
        # 将归一化后的数据添加到新的DataFrame中
        normalized_data[column] = normalized_column.flatten()

    # 将归一化后的数据与原始数据的其他列合并
    combined_data = pd.concat([data.iloc[:, :1], normalized_data, data.iloc[:, 6:]], axis=1)

    return combined_data


if __name__ == '__main__':
    data = pre_data()

    # 创建孤立森林模型
    model = IsolationForest(contamination=contamination)

    # 训练模型
    model.fit(data)

    # 预测数据中的异常点
    predictions = model.predict(data)

    # 获取异常样本的 "index" 列数据
    anomaly_list = data.iloc[predictions == -1, data.columns.get_loc('index')]
    anomaly_list = anomaly_list.tolist()
    # 打印异常样本的 "index" 列数据
    print(anomaly_list)
