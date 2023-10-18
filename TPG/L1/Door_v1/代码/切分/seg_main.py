from define import *


def preprocess(df):
    df = df['Time', 'Motor', 'Brake', 'Safety', 'Door', 'Distance']

    df['Time'] = pd.to_datetime(df['Time'],
                                errors='coerce',
                                format='%Y-%m-%d %H:%M:%S:%f')

    df.loc[df['Motor'] == 'NAN', 'Motor'] = np.nan
    df['Motor'] = df['Motor'].interpolate()
    df.loc[df['Brake'] == 'NAN', 'Brake'] = np.nan
    df['Brake'] = df['Brake'].interpolate()
    df.loc[df['Door'] == 'NAN', 'Door'] = np.nan
    df['Door'] = df['Door'].interpolate()

    # convert object to float
    for i in ['Motor', 'Brake', 'Safety', 'Door', 'Distance']:
        df[i] = df[i].astype('float')

    # calculate the abs velocity
    df['Velocity'] = np.abs(df['Distance'].diff(periods=20))

    return df


def seg_door(df):
    DoorSeg_list = []

    df['doorseg_flag'] = np.sign(df['Door'] - 0.01)

    doorseg_group = df[df['doorseg_flag'] == 1].groupby((df['doorseg_flag'] != 1).cumsum())

    for _, v in doorseg_group:
        # Door motion cycle list
        DoorSeg_list.append(v)

    DoorSeg_list = list(filter(lambda x: len(x) > 100, DoorSeg_list))

    return DoorSeg_list


def seg_car(df):
    CarSeg_list = []

    # -1 indicates brake close and 1 indicates brake open
    df['carseg_flag'] = np.sign(df['Brake'] - 0.3)

    carseg_group = df[df['carseg_flag'] == 1].groupby((df['carseg_flag'] != 1).cumsum())

    for _, v in carseg_group:
        # Car motion cycle list
        CarSeg_list.append(v)

        # 删除car segment中小于3s的cycle
    CarSeg_list = list(filter(lambda x: len(x) > 60, CarSeg_list))

    return CarSeg_list


def process(month):
    input_directory = fr'E:\TPG\{lift}\{month}\rawcsv'
    output_directory = fr'E:\TPG\{lift}\{month}\pickle'
    
    CarSeg_list1 = []
    DoorSeg_list1 = []

    os.chdir(input_directory)
    # 使用tqdm来显示进度条和文件名
    for file_name in tqdm(glob.glob('*.csv')):            
        df = pd.read_csv(file_name, engine='python', index_col=False)

        df = preprocess(df)

        DoorSeg_list = seg_door(df)
        DoorSeg_list1 += DoorSeg_list

        CarSeg_list = seg_car(df)
        CarSeg_list1 += CarSeg_list
        
    print(f'len(Car): {len(CarSeg_list1)}, len(Door): {len(DoorSeg_list1)}')

    # 如果输出文件夹不存在，则创建它
    if not os.path.exists(output_directory):
        os.makedirs(output_directory)
    # 检查文件夹是否非空
    elif os.listdir(output_directory):
        print(f"{output_directory} is not empty")
        # return
    os.chdir(output_directory)
    # Save the list
    with open(f'TPG_{lift}_Car_{month}', 'wb') as f:
        pickle.dump(CarSeg_list1, f)
    with open(f'TPG_{lift}_Door_{month}', 'wb') as f:
        pickle.dump(DoorSeg_list1, f)


if __name__ == '__main__':
    for month in months:
        print('处理中：',lift,month)
        process(month)