import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import seaborn as sns
import warnings
from tqdm import trange
import torch
import torch.nn as nn
from torch.utils import data
from tqdm import tqdm


def find_df(csv_path, first_data, last_data):
    # 获取文件夹下所有文件列表
    file_list = os.listdir(csv_path)

    for filename in file_list:
        file_date = filename.replace("QM L3_", "").replace(".csv", "")
        # 转换为日期格式
        file_date = pd.to_datetime(file_date).date()  

        date = pd.to_datetime(first_data).date()

        if file_date == date:
            os.chdir(csv_path)
            # 读取CSV文件中的数据
            df = pd.read_csv(filename, index_col = False)  

            df['Time'] = pd.to_datetime(df['Time'], errors='coerce', format='%Y-%m-%d %H:%M:%S:%f')
            df = df.set_index('Time')

            # 根据时间段提取对应的数据，数据中的时间列为'Time'
            df = df.loc[first_data : last_data]

            # convert object to float
            for i in ['Motor', 'Brake', 'Safety', 'Door', 'Resv-1', 'Resv-2', 'Resv-3', 'Distance']:
                df[i] = df[i].astype(float)

            df.loc[df['Motor'] == 'NAN', 'Motor'] = np.nan
            df['Motor'] = df['Motor'].interpolate()
            df.loc[df['Brake'] == 'NAN', 'Brake'] = np.nan
            df['Brake'] = df['Brake'].interpolate()
            df.loc[df['Door'] == 'NAN', 'Door'] = np.nan
            df['Door'] = df['Door'].interpolate()
            df.loc[df['Motor'] == 'NAN', 'Motor'] = np.nan

            # calculate the abs velocity
            df['Velocity'] = np.abs(df['Distance'].diff(periods=20))

            df = df.reset_index(level = 0)

            return df
                
    
def draw_extend(df, month, segID, each_score=0, each_cnt=0):
    fig_L =25
    fig_W = 15
    fontsize = 1.5
    linewidth = 2
    color_left = 'tab:blue'
    color_right = 'tab:red'

    length = len(df['Time'])
    each_score = round(each_score, 3)
    problem = 'door stutter'

    duration = (df['Time'].iloc[-1] - df['Time'].iloc[0]).total_seconds()

    sns.set(rc={'figure.figsize': (fig_L, fig_W)})
    sns.set(font_scale=fontsize)
    fig, (ax1, ax3) = plt.subplots(2,1, sharex=True)

    lns1 = ax1.plot(df['Door'], linestyle='-', linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(df['Brake'], linestyle='-', linewidth=linewidth, color='#2C9F2C', label='Brake')
    lns3 = ax1.plot(df['Safety'], linestyle='-', linewidth=linewidth, color='#9467BD', label='Safety')

    ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color_left)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color_left)
    ax1.set_ylim([0, 2])


    # instantiate a second axes that shares the same x-axis
    ax2 = ax1.twinx()  
    
    lns4 = ax2.plot(df['Motor'], linestyle='-', linewidth=linewidth, color=color_right, label='Motor')
    ax2.grid(False)
    # we already handled the x-label with ax1
    ax2.set_ylabel('Motor Current (A)', color=color_right)
    ax2.tick_params(axis='y', labelcolor=color_right)
    ax2.set_ylim([0, 60])

    # Set x-axis major ticks to weekly interval, on Mondays
    # ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))

    # set all labels in one legend
    lns_upper = lns1 + lns2 + lns3 + lns4
    labs_upper = [l.get_label() for l in lns_upper]
    ax1.legend(lns_upper, labs_upper, ncol=4, loc='upper center')

    plt.title('QMH | '+month+' | Door | #' + str(segID) +' | '+
              str(df['Time'].iloc[0]) +'->' + str(df['Time'].iloc[-1])+
              ' | duration: '+str(duration)+'s | score: '+str(each_score)+' ,'+str(each_cnt)+' | problem: '+problem)


    lns5 = ax3.plot(df['Distance'], linestyle='-', linewidth=linewidth, color=color_left, label='Distance')
    ax3.grid(False)
    ax3.tick_params(axis='y', labelcolor=color_left)
    ax3.set_ylabel('Distance (m)', color=color_left)
    ax3.set_ylim([0, 30])

    ax3.set_xticks([0, 
                    0.125*length,
                    0.25*length,
                    0.375*length,
                    0.5*length,
                    0.625*length,
                    0.75*length,
                    0.875*length,
                    length])
    ax3.set_xticklabels([(df['Time'].iloc[0]).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.125*duration))).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.25*duration))).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.375*duration))).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.5*duration))).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.625*duration))).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.75*duration))).strftime('%H:%M:%S'),
                         (df['Time'].iloc[0]+pd.Timedelta(seconds=int(0.875*duration))).strftime('%H:%M:%S'),                                                  
                         (df['Time'].iloc[-1]).strftime('%H:%M:%S')])

    # otherwise the right y-label is slightly clipped
    fig.tight_layout()

    ax4 = ax3.twinx()  
    
    lns6 = ax4.plot(df['Velocity'], linestyle='-', linewidth=linewidth, color=color_right, label='Velocity')
    ax4.grid(False)


    ax4.set_ylabel('Velocity (m/s)', color=color_right)
    ax4.tick_params(axis='y', labelcolor=color_right)
    ax4.set_ylim([0, 1.5])


    lns_lower = lns5 + lns6
    labs_lower = [l.get_label() for l in lns_lower]
    ax4.legend(lns_lower, labs_lower, ncol=2, loc='upper center')


    os.chdir(save_path)
    plt.savefig('QMH_'+month + '_Door_#' + str(segID))
    plt.close('all')


if __name__ == '__main__':
    warnings.filterwarnings('ignore')

    month = '202209'
    draw_flag = True
    abnormal_threshold = 5

    batch_size = 1024
    criterion = nn.MSELoss(reduction='sum').cuda()

    csv_path = r'E:\QMH\L3\202303\rawcsv'
    save_path = r'E:\QMH\L3\202303\figure_reconstruct'

    os.chdir(r'D:\pro_door_new\pickle')
    doorseg_raw = pd.read_pickle('QMH_L3_Door_202303')

    os.chdir(r'D:\pro_door_new\data\normal')
    normal_name = 'normal_QMH_L3_Door_202303.csv'
    normal = pd.read_csv(normal_name)

    os.chdir(r'D:\pro_door_new\data\index')
    index_name = 'index_QMH_L3_Door_202303.csv'
    index = pd.read_csv(index_name)
    index = index.values.tolist()

    os.chdir(r'D:\pro_door_new\model\v11')
    ai_model = torch.load('model_QMH_L3_door_v11.pt')
    ai_model = ai_model.cuda()
    ai_model.eval()

    test_data = torch.FloatTensor(np.array(normal))
    test_iter = data.DataLoader(test_data, batch_size, shuffle=False, drop_last=True)

    whole_score = []
    k = 0
    for each_data in tqdm(test_iter):
        each_data = each_data.cuda()
        y_pred = ai_model(each_data)
        y_pred = y_pred.squeeze()

        for i in range(batch_size):
            k += 1
            s = criterion(each_data[i], y_pred[i]).cpu().detach().numpy()
            s = round(s, 3)

            whole_score.append(s)

            if draw_flag:
                # 画异常图
                if s > abnormal_threshold:
                    # 设置图像大小为12x5英寸
                    plt.figure(figsize=(12, 5))  

                    plt.plot(each_data[i].cpu().detach().numpy())
                    plt.plot(y_pred[i].cpu().detach().numpy())

                    plt.title('#'+ str(k)+' '+str(s))
                    plt.legend(['origin', 'reconstruct'])

                    os.chdir(save_path)
                    plt.savefig('#'+ str(k) +'.png')
                    plt.close()

    abnormal_index = []
    score = []

    cnt = 0
    for each_score in whole_score:
        if each_score > abnormal_threshold:
            abnormal_index.append(index[cnt])
            score.append(each_score)
        cnt += 1

    abnormal_index = [item for sublist in abnormal_index for item in sublist]
    score = [float(array) if array.ndim == 0 else [float(item) for item in array] for array in score]

    print(len(abnormal_index), normal_name)
    print(abnormal_index)
    print(score)
    
    for loop in trange(len(abnormal_index)):
        each_id = abnormal_index[loop]
        each_seq = doorseg_raw[each_id]
        each_score = score[loop]

        # 获取DataFrame中某一列非零项的个数
        nonzero_count = len(each_seq[each_seq['Door'] > 0])

        if nonzero_count > len(each_seq) / 2:
            # 获取第一个数据
            first_data = each_seq['Time'].iloc[0]
            # 将first_data向前推迟30秒
            first_data = first_data - pd.Timedelta(seconds=30)
            first_data = first_data.strftime('%Y-%m-%d %H:%M:%S')

            # 获取最后一个数据
            last_data = each_seq['Time'].iloc[-1]
            # 将last_data向后推迟30秒
            last_data = last_data + pd.Timedelta(seconds=30)
            last_data = last_data.strftime('%Y-%m-%d %H:%M:%S')

            df = find_df(csv_path, first_data, last_data)
            draw_extend(df, month, each_id, each_score)

        else:
            print(each_id, 'error: unexpected NaN')

        loop += 1