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
from datetime import datetime, timedelta


warnings.filterwarnings('ignore')
mpl.rcParams['agg.path.chunksize'] = 10000


pickle_path = r'E:\PV\T2L1\pro_Door\数据\pickle'
watch_path = r'E:\PV\T2L1\pro_Door\数据\观察'
normal_path = r'E:\PV\T2L1\pro_Door\数据\normal'
index_path = r'E:\PV\T2L1\pro_Door\数据\index'


interval_seconds = 30
threshold_max = 0.2
input_size = 50
floor = 'T2L1'
months = ['202301', '202302', '202303', '202304', '202305', '202306', '202307', '202308']