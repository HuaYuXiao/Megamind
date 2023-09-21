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
pt1_path = r'E:\QMH\L3\pro_Door\图片\figure_pt1'
pt2_path = r'E:\QMH\L3\pro_Door\图片\figure_pt2'


threshold_length = 200
threshold_lower = 0.2
threshold_upper = 0.9
threshold_max = 1
window_size = 120
months = ['202209', '202210', '202211', '202212', '202301', '202302', '202303']

