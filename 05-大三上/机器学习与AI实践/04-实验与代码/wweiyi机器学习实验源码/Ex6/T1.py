import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from sklearn.preprocessing import StandardScaler

plt.rcParams['font.family'] = 'Microsoft YaHei'

def process_data():
    data = pd.read_csv('secom/secom.data',delim_whitespace=True)
    data = data.fillna(data.mean())
    X = data.values


    scaler = StandardScaler()
    X_std = scaler.fit_transform(X)

    cov_matrix = np.cov(X_std,rowvar=False)

    eig_vals,eig_vecs = np.linalg.eigh(cov_matrix)

    sorted_idx = np.argsort(eig_vals)[::-1]
    eig_vals = eig_vals[sorted_idx]
    eig_vecs = eig_vecs[:,sorted_idx]


    explained_variance_ratio = eig_vals / np.sum(eig_vals)
    cum_var_ratio = np.cumsum(explained_variance_ratio)

    plt.figure(figsize=(10, 6))
    plt.plot(cum_var_ratio, color='b', label='PCA')

    plt.xlabel('主成分数量')
    plt.ylabel('解释方差比')
    plt.title('累计解释方差')
    plt.grid(True)
    plt.legend()
    plt.show()

    k = np.argmax(cum_var_ratio >= 0.95) + 1
    print(f'前{k}个主成分可以解释95%的方差')


if __name__ == "__main__":
    process_data()
