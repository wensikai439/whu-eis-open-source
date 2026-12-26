import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt


df = pd.read_csv('china_provincedata.csv')
beijing_data = df[df['provinceShortName'] == '北京']


beijing_data['dateId'] = pd.to_datetime(
    beijing_data['dateId'], format='%Y%m%d')
beijing_data['days_since_start'] = (
    beijing_data['dateId'] - beijing_data['dateId'].min()).dt.days


X = beijing_data['days_since_start'].values.reshape(-1, 1)
y = beijing_data['confirmedCount'].values


X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, shuffle=False)


poly = PolynomialFeatures(degree=3)
X_train_poly = poly.fit_transform(X_train)
X_test_poly = poly.transform(X_test)
model = LinearRegression()
model.fit(X_train_poly, y_train)

y_train_pred = model.predict(X_train_poly)
y_test_pred = model.predict(X_test_poly)


r2_train = r2_score(y_train, y_train_pred)
r2_test = r2_score(y_test, y_test_pred)
print(f"训练集的R^2分数: {r2_train}")
print(f"测试集的R^2分数: {r2_test}")

plt.figure(figsize=(10, 5))


plt.scatter(X, y, color='gray', label='All Real', alpha=0.6)


plt.scatter(X_train, y_train, color='blue', label='Train Real', alpha=0.6)
plt.plot(X_train, y_train_pred, color='cyan',
         label='Train Predicted', linewidth=2)


plt.scatter(X_test, y_test, color='red', label='Test Real', alpha=0.6)
plt.plot(X_test, y_test_pred, color='magenta',
         label='Test Predicted', linewidth=2)

plt.xlabel('Days since start of outbreak')
plt.ylabel('Confirmed Cases')
plt.title('Polynomial Regression for Beijing COVID-19 Cases')
plt.legend()
plt.grid(True)

plt.show()
