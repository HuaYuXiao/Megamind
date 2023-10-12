from define import *


def process(month):
    os.chdir(normal_path)

    dataset_raw = pd.read_csv(f'normal_QMH_L3_Door_{month}.csv',index_col = False )
    dataset = dataset_raw.copy()
    df = pd.DataFrame(columns=['Mean', 'Std','Skew','Kurt','AUC']) 

    for i in trange(len(dataset)):
        temp_data = dataset.iloc[i,0:120] 
        df.loc[i, 'Mean'] = round(np.mean(temp_data), 3)
        df.loc[i, 'Std'] = round(np.std(temp_data), 3)
        df.loc[i, 'Skew'] = round(skew(temp_data), 3)
        df.loc[i, 'Kurt'] = round(kurtosis(temp_data), 3)
        df.loc[i, 'AUC'] = round(np.trapz(temp_data), 3)

    os.chdir(feature_path)
    df.to_csv(f'door_feature_{month}.csv', index=False)


if __name__ == '__main__':
    for month in months:
        print('processing:', month)
        process(month)


