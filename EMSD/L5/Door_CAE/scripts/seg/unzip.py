import sys
sys.path.insert(0, r'E:\Unsupervised-Fault-Detection-System-in-Elevators-Using-Autoencoders\EMSD\L5\Door_CAE\scripts')
from define import *


def unzip(rootPath,dstPath):
    # 遍历文件夹A中的所有文件
    for root, dirs, files in os.walk(rootPath):
        for file in files:
            # 如果文件是.zip文件
            if file.endswith(".zip"):
                month = file[:-4]
                # 打印文件名去掉后缀的部分
                print('处理中：', month)
                # 打开.zip文件
                with zipfile.ZipFile(fr'{rootPath}\{file}', 'r') as zip_ref:
                    dstPath = fr'{rootPath}\{month}\rawcsv'
                    # 解压缩.zip文件到文件夹B中
                    zip_ref.extractall(dstPath)


def main():
    # 遍历文件夹A中的所有文件
    for root, dirs, files in os.walk(rootPath):
        for file in files:
            # 如果文件是.zip文件
            if file.endswith(".zip"):
                month = file[:-4]
                # 打印文件名去掉后缀的部分
                print('处理中：', month)
                # 打开.zip文件
                with zipfile.ZipFile(fr'{rootPath}\{file}', 'r') as zip_ref:
                    dstPath = fr'{rootPath}\{month}\rawcsv'
                    # 解压缩.zip文件到文件夹B中
                    zip_ref.extractall(dstPath)

                for root, dirs, csvs in os.walk(dstPath):
                    for csv in csvs:
                        # 如果文件是.zip文件
                        if csv.endswith(".zip"):
                            # 打开.zip文件
                            with zipfile.ZipFile(fr'{dstPath}\{csv}', 'r') as zip_ref:
                                # 解压缩.zip文件到文件夹B中
                                zip_ref.extractall(dstPath)    
                            # 删除.zip文件
                            os.remove(fr'{dstPath}\{csv}')

                os.remove(fr'{rootPath}\{file}')                
                            

if __name__ == '__main__':
    try:
        main()
    except FileNotFoundError as e:
        print(e)
    except zipfile.BadZipFile as e:
        print(e)

