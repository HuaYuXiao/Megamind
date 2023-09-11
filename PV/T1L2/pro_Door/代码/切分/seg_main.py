from define import *
from function_PV import *


def process(floor, month):
    for floor in floors:
        for month in months:
            print('processing: ', floor, month)
            input_directory = fr'E:\PV\{floor}\{month}\rawcsv'
            output_directory = fr'E:\PV\{floor}\{month}\pickle'
            
            # 如果输出文件夹不存在，则创建它
            if not os.path.exists(output_directory):
                os.makedirs(output_directory)
            # 检查文件夹是否非空
            elif os.listdir(output_directory):  
                print(f"{output_directory} is not empty")
                # return

            CarSeg_list = []
            DoorSeg_list = []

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
            process(floor, month)
