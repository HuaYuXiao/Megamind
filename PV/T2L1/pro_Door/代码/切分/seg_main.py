from define import *


def preprocess(df):
    df = df[['Time', 'Motor', 'Brake', 'Safety', 'Door', 'Distance']]

    df['Time'] = pd.to_datetime(df['Time'], format='%Y-%m-%d %H:%M:%S:%f', errors='coerce')
    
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


def seg_door(df, floor):
    DoorSeg_list = []

    if floor == 'T1L1':
        df['doorseg_flag'] = (df['Door'] > 0.1) & (df['Brake'] < 0.1)
    elif floor == 'T1L2':
        df['doorseg_flag'] = (df['Door'] > 0.05) & (df['Brake'] < 0.1)
    elif floor == 'T2L1':
        df['doorseg_flag'] = (df['Door'] > 0.05) & (df['Brake'] < 0.1)
    elif floor == 'T2L2':
        df['doorseg_flag'] = (df['Door'] > 0.06) & (df['Brake'] < 0.1)

    doorseg_group = df[df['doorseg_flag'] == 1].groupby((df['doorseg_flag'] != 1).cumsum())
    
    for _, v in doorseg_group:
        if max(v['Door']) > threshold_max:
            DoorSeg_list.append(v)
         
    return DoorSeg_list


def seg_car(df):
    CarSeg_list = []
    
    # -1 indicates brake close and 1 indicates brake open
    df['carseg_flag'] = np.sign(df['Brake']-0.3)

    carseg_group = df[df['carseg_flag'] == 1].groupby((df['carseg_flag'] != 1).cumsum())
    
    for _, v in carseg_group:
        # Car motion cycle list
        CarSeg_list.append(v)  
         
    return CarSeg_list


def process(floor, month):
    input_directory = fr'E:\PV\{floor}\{month}\rawcsv'
    output_directory = fr'E:\PV\{floor}\{month}\pickle'

    # 如果输出文件夹不存在，则创建它
    if not os.path.exists(output_directory):
        os.makedirs(output_directory)
    # 检查文件夹是否非空
    elif os.listdir(output_directory):
        print(f"{output_directory} is not empty")
        # return

    DoorSeg_list = []
    CarSeg_list = []

    os.chdir(input_directory)
    # 使用tqdm来显示进度条和文件名
    for file_name in tqdm(glob.glob('*.csv')):
        df = pd.read_csv(file_name, engine='python', index_col=False)

        df = preprocess(df)
        DoorSeg_list += seg_door(df, floor)
        CarSeg_list += seg_car(df)

    print(f'Door: {len(DoorSeg_list)}, Car: {len(CarSeg_list)}')
    # Save the list
    os.chdir(output_directory)
    with open(f'PV_{floor}_Door_{month}', 'wb') as f:
        pickle.dump(DoorSeg_list, f)
    with open(f'PV_{floor}_Car_{month}', 'wb') as f:
        pickle.dump(CarSeg_list, f)


if __name__ == '__main__':
    for floor in floors:
        for month in months:
            print('processing:', floor, month)
            process(floor, month)
