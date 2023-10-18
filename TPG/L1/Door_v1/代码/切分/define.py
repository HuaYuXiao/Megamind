import pandas as pd
import glob
import pickle
import warnings
import os
from tqdm import tqdm
import matplotlib as mpl
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
from tqdm import trange


warnings.filterwarnings('ignore')
mpl.rcParams['agg.path.chunksize'] = 10000


lift = 'L1'
months = ['202303','202304','202305','202306','202307','202308','202309']


