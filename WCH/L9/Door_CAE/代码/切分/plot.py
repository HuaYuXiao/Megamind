import sys
sys.path.insert(0, 'D:\Github\A-Novel-Self-supervised-Approach-for-Anomaly-Detection-of-Lifts-Based-on-LTSM-Autoencoder\WCH\L9\Door_CAE\代码')
from define import *


def main(month):
    picklePath = fr'E:\{building}\{lift}\{month}\pickle'
    
    for cpnt in ['Door', 'Car']:
        os.chdir(picklePath)
        with open(f'{building}_{lift}_{cpnt}_{month}.pkl', 'rb') as f:
            dataset = pickle.load(f)

        # 如果输出文件夹不存在，则创建它
        figPath = fr'E:\{building}\{lift}\{month}\fig{cpnt}'
        chdir(figPath)
        for i in trange(100):
            seq = dataset[i]
            seq['Time'] = pd.to_datetime(seq['Time'])
            seq = seq.set_index('Time')

            plot(seq, cpnt, month, i)


if __name__ == '__main__':
    for month in months:
        print('处理中：', building, lift, month)
        try:
            main(month)
        except EOFError as e:
            print(e)
        except TypeError as e:
            print(e)
        except ModuleNotFoundError as e:
            print(e)
        except FileNotFoundError as e:
            print(e)
