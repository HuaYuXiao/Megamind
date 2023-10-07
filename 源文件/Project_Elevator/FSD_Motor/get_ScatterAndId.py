from sources import draw_scatter
from sources import get_TrueId
import os
import pandas as pd


os.chdir(r'F:\data\FSD\L1')
df_id = pd.read_csv('Index_Motor_FSD_L1_Car_202205_py39.csv')
os.chdir(r'F:\Project_Elevator\FSD_Motor\pic\202205')
df_score = pd.read_csv('score_202205.csv')
draw_scatter.draw_scatter(df_score)
get_TrueId.get_TrueId(df_score, df_id, 5)
