import os
import pandas as pd
from tqdm import trange
import platform
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import warnings


warnings.filterwarnings('ignore')

pickle_path = r'E:\QMH\L3\pro_Door\pickle'
fig_path = r'E:\QMH\L3\pro_Door\figure_pt2'


# 判断是否为空的阈值
threshold_max = 1
window_size = 120
months = ['202209', '202210', '202211', '202212', '202301', '202302', '202303']

