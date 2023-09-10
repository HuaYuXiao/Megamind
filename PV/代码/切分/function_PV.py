import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates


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
        df['doorseg_flag'] = (np.sign(df['Door']-0.01)+np.sign(0.1-df['Brake']))/2
    elif floor == 'T1L2':
        df['doorseg_flag'] = (np.sign(df['Door']-0.04)+np.sign(0.1-df['Brake']))/2
    elif floor == 'T2L1':
        df['doorseg_flag'] = (np.sign(df['Door']-0.05)+np.sign(0.1-df['Brake']))/2
    elif floor == 'T2L2':
        df['doorseg_flag'] = (np.sign(df['Door']-0.06)+np.sign(0.1-df['Brake']))/2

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


def plt_fig(sequence, fileID, segID):
    sns.set(rc={'figure.figsize': (12, 5)})
    sns.set(font_scale=1.5)
    fig, ax1 = plt.subplots()
    color = 'tab:blue'

    lns1 = ax1.plot(sequence['Door'], 
                    linestyle='-',
                    linewidth=2, 
                    color='#1F77B4', 
                    label='Door')
    
    lns2 = ax1.plot(sequence['Brake'], 
                    linestyle='-',
                    linewidth=2, 
                    color='#2C9F2C', 
                    label='Brake')
    
    lns3 = ax1.plot(sequence['Safety'], 
                    linestyle='-',
                    linewidth=2, 
                    color='#9467BD', 
                    label='Safety')

    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylim([0, 0.4])
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)

    # instantiate a second axes that shares the same x-axis
    ax2 = ax1.twinx()  
    color = 'tab:red'

    lns4 = ax2.plot(sequence['Motor'], 
                    linestyle='-',
                    linewidth=2, 
                    color=color, 
                    label='Motor')
    
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
    ax2.set_ylim([0, 40])

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1 + lns2+lns3+lns4
    labs = [l.get_label() for l in lns]

    ax1.legend(lns, labs, ncol=4, loc='upper center')

    plt.title(str(sequence.index[0]) +' -> ' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(fileID + ' #' + str(segID) + ' [Duration:' + str(duration) + 's]')

