import numpy as np


def get_TrueId(df_score, df_Id, threshold):
    df2 = list(np.array(df_score).squeeze(-1))
    df3 = list(np.array(df_Id).squeeze(-1))
    ret = []
    for i in range(len(df2)):
        if df2[i] > threshold:
            ret.append(df3[i])
    print(len(ret))
    print(ret)
