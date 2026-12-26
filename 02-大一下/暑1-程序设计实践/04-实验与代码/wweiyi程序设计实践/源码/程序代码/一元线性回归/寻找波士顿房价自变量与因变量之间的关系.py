from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import PolynomialFeatures
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np


n = 'boston_house.csv'
df = pd.read_csv(n)
print("装载原始数据维度", df.shape)


features = df.iloc[:, :-1].values
price = df.iloc[:, -1].values


feature_names = ['CRIM', 'ZN', 'INDUS', 'CHAS', 'NOX', 'RM', 'AGE', 'DIS', 'RAD', 'TAX', 'PTRATIO', 'B', 'LSTAT']
print(feature_names)

np.set_printoptions(formatter={'float': '{:0.2f}'.format})

print("波士顿房屋价格:")
print("最低:%.2f, 最高:%.2f, 平均:%.2f, 中位数:%.2f, 标准差:%.2f" % 
      (np.min(price), np.max(price), np.mean(price), np.median(price), np.std(price)))


import math

total_plots = len(feature_names)
row_num = 4
col_num = 4

num_rows = math.ceil(total_plots / col_num)

plt.figure(figsize=(20, 5 * num_rows)) 

for index in range(total_plots):
    plt.subplot(num_rows, col_num, index + 1)
    plt.scatter(features[:, index], price, label=feature_names[index], alpha=0.6)
    plt.xlabel(feature_names[index])
    plt.ylabel('Price')
    plt.title(feature_names[index] + " - price")
    plt.legend()
    plt.tight_layout()

plt.subplots_adjust(wspace=0.3, hspace=0.5)
plt.show()