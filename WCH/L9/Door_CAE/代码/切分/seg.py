import sys
sys.path.insert(0, 'D:\Github\A-Novel-Self-supervised-Approach-for-Anomaly-Detection-of-Lifts-Based-on-LTSM-Autoencoder\WCH\L9\Door_CAE\代码')
from define import *


def preprocess(df):
    df = df[['Time', 'Motor', 'Brake', 'Door', 'Distance', 'Safety']]

    df['Time'] = pd.to_datetime(df['Time'],
                                errors='coerce',
                                format='%Y-%m-%d %H:%M:%S:%f')

    # convert object to float
    for i in ['Motor', 'Brake', 'Door', 'Distance', 'Safety']:
        df.loc[df[i] == 'NAN', i] = np.nan
        df[i] = df[i].astype('float')

    # calculate the abs velocity
    df['Velocity'] = np.abs(df['Distance'].diff(periods=20))

    # Interpolate NaN values linearly
    df.interpolate(method='pad', inplace=True)

    return df


def segDoor(df):
    doorList = []
    df['doorFlag'] = (df['Safety'] < 0.2) & (df['Door'] > 0.12)

    doorGroup = df.groupby((df['doorFlag'] != 1).cumsum())

    for _, v in doorGroup:
        # Door motion cycle list
        if max(v['Door']) > 0.2 and len(v) > validLen:
            # 假设 df 是你的 DataFrame，'column_to_remove' 是你要删除的列名
            v.drop(['doorFlag', 'Safety'], axis=1, inplace=True)
            doorList.append(v)

    return doorList


def segCar(df):
    carList = []

    # -1 indicates brake close and 1 indicates brake open
    df['carFlag'] = np.sign(df['Brake']-0.3)

    carGroup = df.groupby((df['carFlag'] != 1).cumsum())

    for _, v in carGroup:
        # Car motion cycle list
        if len(v) > 100:
            # 使用rolling方法进行均值滤波
            v['Motor'] = v['Motor'].rolling(window=10).mean()
            v['Motor'] = v['Motor'].rolling(window=5).mean()
            v.drop(['carFlag', 'Safety'], axis=1, inplace=True)
            carList.append(v)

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
    # 使用 ThreadPoolExecutor，可以根据需要选择 ThreadPoolExecutor 或 ProcessPoolExecutor
    with concurrent.futures.ThreadPoolExecutor() as executor:
        executor.map(main, months)
