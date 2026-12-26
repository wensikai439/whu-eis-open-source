from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

file_path = 'boston_house.csv'
df = pd.read_csv(file_path)

features = ['RM', 'AGE', 'LSTAT']

scaler = StandardScaler()


for i in features:
    X = df.loc[:, [i]]
    y = df.loc[:, ['MEDV']]

   # X=scaler.fit_transform(X)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, shuffle=True, random_state=42)
lr = LinearRegression().fit(X_train, y_train)
plt.scatter(X, y, c='b', s=60)
plt.plot(X, lr.predict(X), c='r')
plt.title('Boston housing relations with '+i)
print(i+" 训练数据集得分:", lr.score(X_train, y_train))
print(i+" 测试数据集得分:", lr.score(X_test, y_test))
plt.show()  
