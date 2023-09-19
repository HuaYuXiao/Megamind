import os
import pandas as pd
import numpy as np
import warnings
import torch
import torch.nn as nn
from torch.utils import data


warnings.filterwarnings('ignore')
# 设置打印选项，显示整数而不是科学计数法
pd.set_option('display.float_format', '{:.0f}'.format)


normal_path = r'E:\QMH\L3\pro_Door\data\normal'


batch_size = 1024
criterion = nn.MSELoss(reduction='sum').cuda()
month = ['202209', '202210', '202211', '202212', '202301', '202302', '202303']
