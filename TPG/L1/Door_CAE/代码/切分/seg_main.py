from define import *


def preprocess(df):
    df = df[['Time', 'Motor', 'Brake', 'Safety', 'Door', 'Distance']]

    df['Time'] = pd.to_datetime(df['Time'],
                                errors='coerce',
                                format='%Y-%m-%d %H:%M:%S:%f')

    df.loc[df['Motor'] == 'NAN', 'Motor'] = np.nan
    df.loc[df['Brake'] == 'NAN', 'Brake'] = np.nan
    df.loc[df['Door'] == 'NAN', 'Door'] = np.nan

    # convert object to float
    for i in ['Motor', 'Brake', 'Safety', 'Door', 'Distance']:
        df[i] = df[i].astype('float')

    # calculate the abs velocity
    df['Velocity'] = np.abs(df['Distance'].diff(periods=20))

    return df


def seg_door(df):
    doorList = []

    df['doorFlag'] = (df['Door'] > 0.05) & (df['Brake'] < 0.2)

    doorseg_group = df[df['doorFlag'] == 1].groupby((df['doorFlag'] != 1).cumsum())

    for _, v in doorseg_group:
        # Door motion cycle list
        if len(v) > 100 and max(v['Door']) > 0.2:
            doorList.append(v)

    return doorList


def seg_car(df):
    carList = []

    # -1 indicates brake close and 1 indicates brake open
    df['carFlag'] = np.sign(df['Brake'] - 0.2)

    carseg_group = df[df['carFlag'] == 1].groupby((df['carFlag'] != 1).cumsum())

    for _, v in carseg_group:
        # Car motion cycle list
        if len(v) > 20:
            carList.append(v)

    return carList


def process(month):
    input_directory = fr'E:\TPG\{lift}\{month}\rawcsv'
    output_directory = fr'E:\TPG\{lift}\{month}\pickle'
    
    carList1 = []
    doorList1 = []

    os.chdir(input_directory)
    # 使用tqdm来显示进度条和文件名
    for file_name in tqdm(glob.glob('*.csv')):            
        df = pd.read_csv(file_name, engine='python', index_col=False)

        df = preprocess(df)

        doorList = seg_door(df)
        doorList1 += doorList

        carList = seg_car(df)
        carList1 += carList

    lenDoor = len(doorList1)
    lenCar = len(carList1)
    print(f'门样本数={lenDoor}，车样本数={lenCar}')
    if lenDoor > lenCar * 3 or lenDoor > lenCar * 3:
        raise ValueError("门车样本数失衡，请再次检查算法")

    # Save the list，如果输出文件夹不存在，则创建它
    if not os.path.exists(output_directory):
        os.makedirs(output_directory)
    # 检查文件夹是否非空
    elif os.listdir(output_directory):
        print(f"{output_directory} is not empty")
        # return
    os.chdir(output_directory)
    with open(f'TPG_{lift}_Car_{month}', 'wb') as f:
        pickle.dump(carList1, f)
    with open(f'TPG_{lift}_Door_{month}', 'wb') as f:
        pickle.dump(doorList1, f)


if __name__ == '__main__':
    for month in months:
        print('处理中：', lift, month)
        process(month)
