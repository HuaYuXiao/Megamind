from define import *
from model import *


def pre_data():
    os.chdir(feature_path)
    # 加载测试集数据
    test_data = pd.read_csv('door_feature_202210.csv')
    # 转换为NumPy数组
    data_copy = test_data.iloc[:, 1:6]
    data_copy = data_copy.values

    # 数据预处理
    scaler = MinMaxScaler()
    data_scaled = scaler.fit_transform(data_copy)

    return data_scaled


def get_index(anomaly_indices):
    anomaly_indices = anomaly_indices.tolist()

    os.chdir(index_path)
    df_index = pd.read_csv('index_QMH_L3_Door_202210.csv')

    abnormal_list = []
    for i in anomaly_indices:
        abnormal_list.append(int(df_index.loc[i, ]))

    # 打印异常样本的编号
    print(abnormal_list)
    return abnormal_list


if __name__ == '__main__':
    model_version = 'QM_L3_door_v18.pth'
    test_data = pre_data()

    model = Autoencoder(input_dim, encoding_dim)
    # 加载训练好的模型权重
    os.chdir(model_path)
    model.load_state_dict(torch.load(model_version))

    # 转换数据为PyTorch张量
    test_tensor = torch.FloatTensor(test_data)

    # 使用模型进行推断
    with torch.no_grad():
        reconstructed_data = model(test_tensor)

    # 计算重构误差
    reconstruction_error = torch.abs(test_tensor - reconstructed_data)

    # 判断样本是否异常
    anomalies = torch.sum(reconstruction_error > abnormal_threshold, dim=1)
    anomaly_indices = np.where(anomalies > 0)[0]
    abnormal_list = get_index(anomaly_indices)
