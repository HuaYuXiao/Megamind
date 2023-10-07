from matplotlib import pyplot as plt
import numpy as np


def draw_scatter(df_score):
    score = np.array(df_score)
    x = np.arange(1, len(score) + 1, 1)
    plt.scatter(x, score, s=np.pi * 2 ** 2, alpha=0.6)
    plt.ylim(0, 70)
    plt.savefig('scatter.jpg')
    plt.close()
