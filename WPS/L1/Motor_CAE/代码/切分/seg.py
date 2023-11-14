import sys
sys.path.insert(0, 'E:\WPS\L1\Motor_CAE\代码')
from define import *


def preprocess(df):
    df = df[['Time', 'Motor', 'Brake', 'Door', 'Distance']]

    df['Time'] = pd.to_datetime(df['Time'],
                                errors='coerce',
                                format='%Y-%m-%d %H:%M:%S:%f')

    df.loc[df['Motor'] == 'NAN', 'Motor'] = np.nan
    df.loc[df['Brake'] == 'NAN', 'Brake'] = np.nan
    df.loc[df['Door'] == 'NAN', 'Door'] = np.nan

    # convert object to float
    for i in ['Motor', 'Brake', 'Door', 'Distance']:
        df[i] = df[i].astype('float')

    # calculate the abs velocity
    df['Velocity'] = np.abs(df['Distance'].diff(periods=20))

    # 在原地将 NaN 替换为零
    df.fillna(0, inplace=True)

    # 将信号列的数据保留2位小数
    for i in ['Motor', 'Brake', 'Door', 'Distance', 'Velocity']:
        df[i] = df[i].round(3)

    return df


def segDoor(df):
    doorList = []
    df['doorFlag'] = df['Door'] > 0.18

    doorseg_group = df[df['doorFlag'] == 1].groupby((df['doorFlag'] != 1).cumsum())
    for _, v in doorseg_group:
        # Door motion cycle list
        if len(v) > validLen:
            # 假设 df 是你的 DataFrame，'column_to_remove' 是你要删除的列名
            v.drop('doorFlag', axis=1, inplace=True)
            doorList.append(v)

    return doorList


def segCar(df):
    carList = []

    # -1 indicates brake close and 1 indicates brake open
    df['carFlag'] = df['Brake'] > 0.18

    carseg_group = df[df['carFlag'] == 1].groupby((df['carFlag'] != 1).cumsum())

    for _, v in carseg_group:
        # Car motion cycle list
        if len(v) > 100:
            v.drop('doorFlag', axis=1, inplace=True)
            # 使用rolling方法进行均值滤波
            v['Motor'] = v['Motor'].rolling(window=10).mean()
            v['Motor'] = v['Motor'].rolling(window=5).mean()
            carList.append(v)

    # 假设 df 是你的 DataFrame，'column_to_remove' 是你要删除的列名
    df.drop('carFlag', axis=1, inplace=True)

    return carList


def main(month):
    inputDirectory = fr'E:\{building}\{lift}\{month}\rawcsv'
    outputDirectory = fr'E:\{building}\{lift}\{month}\pickle'
    
    carListAll = []
    doorListAll = []

    os.chdir(inputDirectory)
    # 使用tqdm来显示进度条和文件名
    for file_name in tqdm(glob.glob('*.csv')):            
        df = pd.read_csv(file_name, engine='python', index_col=False)

        df = preprocess(df)

        doorList = segDoor(df)
        doorListAll += doorList

        carList = segCar(df)
        carListAll += carList

    lenDoor = len(doorListAll)
    lenCar = len(carListAll)
    print(f'门样本数={lenDoor}，车样本数={lenCar}')

    if lenDoor > lenCar * 2.5 or lenDoor > lenCar * 2.5:
        print("门车样本数失衡，请重新检查")
    if lenDoor < 1000 or lenDoor < 1000:
        print("门车样本数过少，请重新检查")

    chdir(outputDirectory)
    # 检查文件夹是否非空
    if os.listdir(outputDirectory):
        print("文件夹非空，将覆盖原文件")
    with open(f'{building}_{lift}_Door_{month}.pkl', 'wb') as f:
        pickle.dump(doorListAll, f)
    with open(f'{building}_{lift}_Car_{month}.pkl', 'wb') as f:
        pickle.dump(carListAll, f)    


if __name__ == '__main__':
    for month in months:
        print('处理中：', building, lift, month)
        main(month)
