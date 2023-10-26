import pandas as pd
import glob
import pickle
import warnings
import os
from tqdm import tqdm
import matplotlib as mpl
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
from tqdm import trange


warnings.filterwarnings('ignore')
mpl.rcParams['agg.path.chunksize'] = 10000


bld = 'WCH'
lift = 'L9'
pklTp = 'Car'
cpnt = 'Motor'
months = ['202301','202302','202303','202304','202305','202306']

# 定义滑动窗口的大小
wdSz1 = 10
wdSz2 = 5
