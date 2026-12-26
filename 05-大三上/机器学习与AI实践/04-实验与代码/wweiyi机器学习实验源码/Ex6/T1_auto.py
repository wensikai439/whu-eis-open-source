import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.metrics import explained_variance_score
from sklearn.preprocessing import StandardScaler

plt.rcParams['font.family'] = 'Microsoft YaHei'

data = pd.read_csv('secom/secom.data',delim_whitespace=True)

data = data.fillna(data.mean())

X = data.values

scaler = StandardScaler()
X_std = scaler.fit_transform(X)

pca = PCA()
pca.fit(X_std)

explained_variance_ratio = pca.explained_variance_ratio_
cum_var_ratio = np.cumsum(explained_variance_ratio)

plt.figure(figsize=(10,6))
plt.plot(cum_var_ratio,color = 'b',label = 'PCA')

plt.xlabel('主成分数量')
plt.ylabel('解释方差比')
plt.title('累计解释方差')
plt.grid(True)
plt.legend()
plt.show()

k = np.argmax(cum_var_ratio >= 0.95) +1
print(f'前{k}个主成分可以解释95%的方差')
