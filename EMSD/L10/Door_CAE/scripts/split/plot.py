import sys
sys.path.insert(0, r'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\EMSD\L10\Door_CAE\scripts')
from define import *


def main(month):
    picklePath = fr'{rootPath}\{month}\pickle'
    
    for cpnt in ['Door', 'Car']:
        os.chdir(picklePath)
        with open(f'{building}_{lift}_{cpnt}_{month}.pkl', 'rb') as f:
            dataset = pickle.load(f)

        # 如果输出文件夹不存在，则创建它
        figPath = fr'{rootPath}\{month}\fig{cpnt}'
        chdir(figPath)
        for i in trange(100):
            seq = dataset[i]
            seq['Time'] = pd.to_datetime(seq['Time'])
            seq = seq.set_index('Time')

            plot(seq, cpnt, month, i)


if __name__ == '__main__':
    for month in months:
        print('processing: ', building, lift, month)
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
