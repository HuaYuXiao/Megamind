import os
import pandas as pd
import numpy as np
import warnings
import torch
import torch.nn as nn
from torch.utils import data
import matplotlib.pyplot as plt

def draw_matrix(matrix_pt1, matrix_all, matrix_mix):
    matrices = [matrix_pt1, matrix_all, matrix_mix]
    titles = ["Matrix 1", "Matrix 2", "Matrix 3"]

    fig, axes = plt.subplots(1, 3, figsize=(18, 4))

    for i, (matrix, title) in enumerate(zip(matrices, titles)):
        ax = axes[i]

        # 设置白色背景
        ax.set_facecolor('white')

        # 绘制矩阵中的数字
        for row in range(matrix.shape[0]):
            for col in range(matrix.shape[1]):
                ax.text(col, row, "{:.2e}".format(matrix[row, col]),
                        va='center', ha='center', fontsize=12, color='black')

        ax.set_title(title)

        # 去除坐标轴
        ax.axis('off')

    # 调整子图布局
    plt.tight_layout()

    # 保存图片
    os.chdir(r'E:\QMH\L3\pro_Door\result')
    plt.savefig('matrix_comparison.png', bbox_inches='tight')

    plt.show()

if __name__ == '__main__':
    matrix_pt1 = np.array([[1.39e2, 4e1], [1.32e3, 3.38286e5]])
    matrix_all = np.array([[2.5e2, 1.8e1], [8.72e2, 1.4285e5]])
    matrix_mix = np.array([[7.21e1, 9.3e1], [2.05e3, 2.9382e5]])

    draw_matrix(matrix_pt1, matrix_all, matrix_mix)
