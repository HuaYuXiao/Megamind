from define import *


def preprocess(df):
    df = df[['Time', 'Motor', 'Brake', 'Safety', 'Door', 'Distance']]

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
        # Door motion cycle list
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
