import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt


df = pd.read_csv('boston_house.csv')

cut = 0.05
X_rm = df[['RM']].values.reshape(-1, 1)
y_medv = df['MEDV'].values
X_rm_train, X_rm_test, y_rm_train, y_rm_test = train_test_split(
    X_rm, y_medv, test_size=cut, shuffle=True, random_state=43)
poly = PolynomialFeatures(degree=5)
X_rm_train_poly = poly.fit_transform(X_rm_train)
X_rm_test_poly = poly.transform(X_rm_test)
X_rm_poly = poly.transform(X_rm)
model_rm = LinearRegression()
model_rm.fit(X_rm_train_poly, y_rm_train)
y_rm_pred = model_rm.predict(X_rm_poly)
print("RM训练集得分:", model_rm.score(X_rm_train_poly, y_rm_train))
print("RM测试集得分:", model_rm.score(X_rm_test_poly, y_rm_test))
plt.scatter(X_rm, y_medv, c='b', label="Actual")
plt.plot(X_rm, y_rm_pred, c='r', label="Predict")
plt.xlabel('RM')
plt.ylabel('MEDV')
plt.title("The Relations between MEDV and RM")
plt.legend()
plt.show()
plt.close()


X_age = df[['AGE']].values.reshape(-1, 1)
X_age_train, X_age_test, y_age_train, y_age_test = train_test_split(
    X_age, y_medv, test_size=cut, shuffle=True, random_state=43)

X_age_train_poly = poly.fit_transform(X_age_train)
X_age_test_poly = poly.transform(X_age_test)
X_age_poly = poly.transform(X_age)

model_age = LinearRegression()
model_age.fit(X_age_train_poly, y_age_train)

y_age_pred = model_age.predict(X_age_poly)

print("AGE训练集得分:", model_age.score(X_age_train_poly, y_age_train))
print("AGE测试集得分:", model_age.score(X_age_test_poly, y_age_test))

plt.scatter(X_age, y_medv, c='b', label="Actual")
plt.plot(X_age, y_age_pred, c='r', label="Predict")
plt.xlabel('AGE')
plt.ylabel('MEDV')
plt.title("The Relations between MEDV and AGE")
plt.legend()
plt.show()
plt.close()


X_lstat = df[['LSTAT']].values.reshape(-1, 1) 
X_lstat_train, X_lstat_test, y_lstat_train, y_lstat_test = train_test_split(
    X_lstat, y_medv, test_size=cut, shuffle=True, random_state=43)

X_lstat_train_poly = poly.fit_transform(X_lstat_train)
X_lstat_test_poly = poly.transform(X_lstat_test)
X_lstat_poly = poly.transform(X_lstat)

model_lstat = LinearRegression()
model_lstat.fit(X_lstat_train_poly, y_lstat_train)

y_lstat_pred = model_lstat.predict(X_lstat_poly)

print("LSTAT训练集得分:", model_lstat.score(X_lstat_train_poly, y_lstat_train))
print("LSTAT测试集得分:", model_lstat.score(X_lstat_test_poly, y_lstat_test))

plt.scatter(X_lstat, y_medv, c='b', label="Actual")
plt.plot(X_lstat, y_lstat_pred, c='r', label="Predict")
plt.xlabel('LSTAT')
plt.ylabel('MEDV')
plt.title("The Relations between MEDV and LSTAT")
plt.legend()
plt.show()
plt.close()
