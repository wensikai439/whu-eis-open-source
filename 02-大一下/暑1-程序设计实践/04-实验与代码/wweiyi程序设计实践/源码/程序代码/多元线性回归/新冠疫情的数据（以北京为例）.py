from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np


df = pd.read_csv('china_provincedata.csv')
beijing_data = df[df['provinceShortName'] == '北京']


X = beijing_data[['id', 'dateId', 'confirmedIncr', 'curedCount', 'curedIncr',
                  'deadCount', 'deadIncr', 'suspectedCount', 'suspectedCountIncr']]
y = beijing_data['confirmedCount']


X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, shuffle=False)


lr = LinearRegression()
lr.fit(X_train, y_train)

print("训练集得分:", lr.score(X_train, y_train))
print("测试集得分:", lr.score(X_test, y_test))

y_pred = lr.predict(X)

day = len(y)

length = range(1, day+1)

plt.title('The True data vs predict data')
plt.plot(length, y, color='b', label='True')
plt.plot(length, y_pred, color='r', label='Predict')
plt.legend()
plt.xlabel('Day(day)')
plt.ylabel('InfectedCount(person)')
