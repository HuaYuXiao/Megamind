# 基于自编码器的电梯异常检测方法

<table border="1">
  <caption>项目进展</caption>
  <tr> <th>Building</th> <td colspan="6">EMSD</td> 
                         <td colspan="6">WCH</td> 
                         <td colspan="4">PV</td> 
                         <td  colspan="1">WPS</td> 
                         <td colspan="1">OBS</td> 
                         <td colspan="2">VTC</td> 
                         <td colspan="4">FSD</td> 
                         <td colspan="1">TPG</td> 
                         <td colspan="1">QMH</td> 
                         <td colspan="1">QEH</td> 
                         <td colspan="2">HWE</td> </tr>
  
  <tr> <th>Lift</th> <td>L5</td> <td>L6</td> <td>L8</td> <td>L10</td> <td>L11</td> <td>L12</td> 
                     <td>L1</td> <td>L2</td> <td>L8</td> <td>L9</td> <td>L13</td> <td>L15</td> 
                     <td>T1L1</td> <td>T1L2</td> <td>T2L1</td> <td>T2L2</td> 
                     <td>L1</td> 
                     <td>L16</td> 
                     <td>L4</td> <td>L5</td> 
                     <td>L1</td> <td>L2</td> <td>L3</td> <td>L4</td> 
                     <td>L1</td> 
                     <td>L3</td> 
                     <td>L8</td> 
                     <td>L1</td> <td>L2</td> </tr>
                     
  <tr> <th>Door Motor</th> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> 
                     <td>LAE</td> <td>LAE</td> <td>TODO</td> <td>LAE</td> <td>TODO</td> <td>TODO</td> 
                     <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> 
                     <td>TODO</td> 
                     <td>TODO</td> 
                     <td>TODO</td> <td>TODO</td> 
                     <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> 
                     <td>CAE</td> 
                     <td>CAE</td> 
                     <td>LAE</td> 
                     <td>TODO</td> <td>TODO</td> </tr>
  
  <tr> <th>Traction Motor</th> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> 
                      <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>VAE</td> <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> 
                      <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> 
                      <td>LAE</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> 
                      <td>LAE</td> 
                      <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> </tr>
  
  <tr> <th>Brake Coil</th> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> 
                      <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> 
                      <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> 
                      <td>CAE</td> 
                      <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> </tr>
</table>


## 写在前面

### 环境配置

python版本：3.8.0至3.9.13均可，推荐通过Anaconda管理

pandas版本：1.4.4

<mark>注意：版本不匹配将导致很严重的问题！如果遇到`ModuleNotFoundError: No module named 'pandas.core.indexes.numeric'`的报错，请检查pandas版本。


### 一些工具

#### Visual Studio Code

一款轻量级的IDE，插件丰富，支持多种编程语言。

![img.png](%CD%BC%C6%AC%2Fimg.png)

真心推荐下载安装以下插件：

- Code Runner：要debug时，用它就很舒服

![img_4.png](示例项目/图片/img_4.png)

- GitHub Copilot：强推！一款针对编程设计的强大AI，请自己去官网申请学生账号

![img_3.png](示例项目/图片/img_3.png)

- Project Manager：强推！管理项目用它，井井有条

![img_2.png](示例项目/图片/img_2.png)

缺点在于复制粘贴时格式会乱得一塌糊涂，请自行取舍。

#### Pycharm

一款针对python的IDE，在代码格式方面很友好，debug时非常丝滑，尤其针对数据科学的项目。同样也支持GitHub Copilot。

![img.png](示例项目/图片/img.png)

#### Github Desktop

在GitHub上管理你的项目，用这个软件可以省去很多麻烦。我在GitHub上有一个私人仓库整理了该项目的所有文件，你可以联系我成为合作者，一起完善优化。

#### ChatGPT

这个不用多说了吧，写程序基本离不开的。

![img_5.png](示例项目/图片/img_5.png)

#### EndNote

管理参考文献用的，网页版和应用版结合使用，体验感很棒。

## 代码

这是一个切分+模型的示例项目，本文以`TPG L1 Door`为例。有些代码很久没维护，可能已经不再好使，请自行修正！

### 切分

#### define.py

该文件定义了切分程序调用的包和一些常量。

<mark>注意：移植到其他电梯上时，只要修改以下常量就行。

```
bld = 'TPG'
lift = 'L1'
cpnt = 'Door'
months = ['202307', '202308', '202309','202301', '202302', '202303','202304', '202305', '202306']
```

你也可以尝试通过`shell.sh`（目前还是半成品）快速新建一个项目。

#### seg.py

该文件是切分的主程序。

`seg_door`和`seg_car`方法分别定义了门开合和轿厢运行片段的切分逻辑。

```
df['doorFlag'] = (df['Door'] > 0.05) & (df['Brake'] < 0.2)

df['carFlag'] = np.sign(df['Brake'] - 0.2)
```

这意味着在门电流大于0.05且制动电流小于0.2时，门处于开合状态。制动电流大于0.2时，轿厢处于运行状态。

<mark>注意：不同电梯的切分逻辑均不相同，请根据下表自行修改。

WCH
```
if lift == 'L1':
    df['doorseg_flag'] = np.sign(df['Door']-0.01)
elif lift == 'L2':
    df['doorseg_flag'] = (np.sign(df['Door']-0.01)+np.sign(0.1-df['Brake']))/2
elif lift == 'L9':
    df['doorseg_flag'] = np.sign(0.2-df['Safety'])

df['carseg_flag'] = np.sign(df['Brake']-0.3)
```

PV
```
if lift == 'T1L1':
    df['doorseg_flag'] = (df['Door'] > 0.1) & (df['Brake'] < 0.1)
elif lift == 'T1L2' or lift == 'T2L1':
    df['doorseg_flag'] = (df['Door'] > 0.05) & (df['Brake'] < 0.1)
elif lift == 'T2L2':
    df['doorseg_flag'] = (df['Door'] > 0.06) & (df['Brake'] < 0.1)

df['carseg_flag'] = np.sign(df['Brake'] - 0.3)
```

QMH的电流变化多端，这里我们取四分位数进行自动调整。
```
test_df = df['Resv3_KF']
test_df = test_df.dropna()
q1 = np.percentile(test_df.values, 25)
q3 = np.percentile(test_df.values, 75)
threshold = (q1 + q3) / 2
df['doorseg_flag'] = np.sign(threshold-df['Resv-3'])

df['carseg_flag'] = np.sign(df['Brake_KF']-0.01)
```

QEH
```
df['doorseg_flag'] = np.sign(paras['thres_resv3']-df['Resv-3'])

df['carseg_flag'] = np.sign(df['Brake_KF']-0.01)
```

FSD的代码似乎有误，请自行修正。
```
df['doorseg_flag'] = np.sign(0.01 - df['Brake_KF']) 

df['carseg_flag'] = np.sign(df['Brake_KF']-0.01)
```

#### plot.py

该文件用于绘制切分好的片段，为了测试切分是否合理。如果不合理，请修改`seg.py`中的`seg_door`和`seg_car`方法。

<mark>注意：由于电梯系统长期运行会导致零件磨损等问题，电流信号大小会发生变化，请及时调整阈值。

### 模型

模型种类分为`LAE`、`CAE`和`VAE`。推荐使用`CAE`（首选）或`LAE`，对`VAE`的研究尚不成熟，如果你有兴趣可以自行探索。

#### define.py

研究对象和模型选择，有`Door`、`Motor`和`Brake`三种信号，需要单独建模。

```
cpnt = 'Door'
mdTp = 'CAE'
```

选择合适的训练集和测试集，请根据实际情况自行调整。

```
months_train = ['202307', '202308', '202309']
months_test = ['202301', '202302', '202303','202304', '202305', '202306']
months = months_train + months_test
```

针对`CAE`有以下几个超参比较关键，`input_size`定义了每个样本的尺寸，在`getData`时，请选择合适的时长。其余几个参数不建议修改，如果`input_size`较小，其余参数也请适当减小。

```
input_size = 160
kernel_size = 8
stride = 3
padding = 3
```

损失函数可以选择`L1`，也可以是`MSE`，一个不行换另一个。 训练轮次100到300比较合适。

```
criterion = nn.MSELoss(reduction='mean').cuda()
epoch = 100
lr = 0.001
```

分数倍率和异常阈值根据实际训练所得的结果进行调整。

```
magnification = 1
abnormal_threshold = 4
```

### getData.py

`main`方法中，定义了制作数据集的规则。

对于一般电梯，采用默认方案。

```
if len(testSeq) < input_size:
    num_zeros_to_add = input_size-len(testSeq)
    testSeq += [0]*num_zeros_to_add
else:
    testSeq = testSeq[:input_size]

signal += testSeq
index.append(i)
```

<mark>注意：如果切分后的样本经常包含两个及以上的运行片段，请采用以下方案。`QMH`就是这样的，请留意`观测`文件夹下的数据集样本是否合理。

```
if len(test_seq) <= window_size:
    if max(test_seq) < threshold_max:
        continue
    
    normalize = test_seq.copy()
    if not isinstance(test_seq, list):
        test_seq = test_seq.tolist()
    if not isinstance(normalize, list):
        normalize = normalize.tolist()

    padding_length = input_size - len(test_seq)
    normalize.extend([0] * padding_length)
    
    normal += normalize
    index.append(i)
    
    if len(test_seq) > window_size:
    for j in range(0, len(test_seq), window_size):
        sub_no = int(j/window_size)
        sub_seq = test_seq[j:j + window_size]
    
        if max(sub_seq) < threshold_max:
            continue
    
        normalize = sub_seq.copy()
        if not isinstance(test_seq, list):
            test_seq = test_seq.tolist()
        if not isinstance(normalize, list):
            normalize = normalize.tolist()

        padding_length = input_size - len(sub_seq)
        normalize.extend([0] * padding_length)
    
        normal += normalize
        index.append(i)
```

`testFlag`用于控制是否输出训练集样本图片，在尚未确定数据合理性之前，建议设置为`True`，画个100张图观察一下。

默认情况下会调用`plot_short`，切分样本过长则会调用`plot_long`。

```
def plot_short(month, normalize, i):
    _, ax = plt.subplots()
    ax.plot(normalize, color='red', label='Normalized Sequence')
    ax.set_title(str(i))
    ax.legend()
    os.chdir(watch_path)
    plt.savefig(f'{month} {i}.png')
    plt.close()

def plot_long(month, normalize, i, sub_no, sub_seq):
    _, ax = plt.subplots()
    ax.plot(normalize, color='red', label='Normalized Sequence')
    ax.set_title(str(i)+'-'+str(sub_no)+' '+str(len(sub_seq)))
    ax.legend()
    os.chdir(watch_path)
    plt.savefig(f'{month} {i}-{sub_no}.png')
    plt.close('all')
```

#### train.py

请提前设置好训练集的数据来源，这里我并没有优化好。请根据`define.py`中的`months_train`自行修改，使得程序更优雅。

```
data1 = pd.read_csv(f'信号_{bld}_{lift}_Door_202307.csv')
data2 = pd.read_csv(f'信号_{bld}_{lift}_Door_202308.csv')
data3 = pd.read_csv(f'信号_{bld}_{lift}_Door_202309.csv')
train_data = pd.concat([data1, data2, data3], ignore_index=True)
```

在设置好`mdVs`后，就可以开始训练了。

程序会自动记录模型训练的过程，保存在`模型总结.txt`中。如果你还有其他需要记录的信息，可以在`save_model`方法中自行修改。

训练完成后，在`模型`文件夹下会生成损失曲线图，请检查是否收敛。

![TPG_L1_Door_v4.png](%E6%A8%A1%E5%9E%8B%2Fv4%2FTPG_L1_Door_v4.png)

若不收敛请按照以下顺序依次检查：

1. 训练集数据是否存在`nan`
2. 训练集数据的片段选取是否合适
3. 模型超参是否合理，尤其是`kernel_size`和`stride`
4. 学习率是否过大或过小
5. 损失函数选择是否合理

如果上述方案均不能解决问题，请尝试修改模型结构。目前的`CAE`普遍采用双层卷积，能较好地学习数据的时序特征，你可以尝试采用`LAE`，或者将LSTM和CNN结合，这个我还没试过。

#### drawModel.py

该文件用于绘制测试得到的异常值散点图，方便观察以便确定倍率和阈值。一般情况下，利用倍率将阈值控制在2到5之间。

![Scatter_all.png](%E7%BB%93%E6%9E%9C%2F%E6%95%A3%E7%82%B9%2FScatter_all.png)

KDE用处不大，可以忽略。

#### eval&draw.py

设置好`mdVs`后，一键运行，测试结果将以图片和表格形式存放在`结果`文件夹下。

<mark>注意：如果测试得到的异常样本超过100例，请及时停止，并调整倍率和阈值。

如果测试结果仍然不理想，请检查样本集、模型超参以及模型结构。

#### eval&matrix.py

该文件用于绘制混淆矩阵，方便观察模型的分类效果。这只在已知真实异常样本的情况下才会用到。该文件已经年久失修，请自行修改！
