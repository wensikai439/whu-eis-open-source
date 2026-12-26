import pandas as pd  
import numpy as np  
from sklearn.model_selection import train_test_split  
from sklearn.metrics import r2_score  
from sklearn.preprocessing import PolynomialFeatures  
from sklearn.linear_model import LinearRegression  
import matplotlib.pyplot as plt  
  
# 读取CSV文件  
df = pd.read_csv('boston_house.csv')  
  
# 以RM为自变量，MEDV为因变量进行一元线性回归分析  
X_rm = df[['RM']].values.reshape(-1, 1)  
y_medv = df['MEDV'].values.reshape(-1, 1)  
  
# 创建并训练RM模型  
model_rm = LinearRegression()  
model_rm.fit(X_rm, y_medv)  
  
# 进行预测  
y_pred_rm = model_rm.predict(X_rm)  
  
# 可视化RM与MEDV的关系以及预测值  
plt.figure(figsize=(10, 5))  
plt.scatter(X_rm, y_medv, color='blue', label='Actual MEDV')  
plt.plot(X_rm, y_pred_rm, color='red', linewidth=2, label='Predicted MEDV (RM)')  
plt.xlabel('RM')  
plt.ylabel('MEDV')  
plt.title('MEDV Prediction based on RM')  
plt.legend()  
plt.show()
plt.close()  
  
# 评估模型（RM作为自变量）  
rmse_rm = (mean_squared_error(y_medv, y_pred_rm))**0.5  
r2_rm = r2_score(y_medv, y_pred_rm)  
print(f"RM as feature: RMSE = {rmse_rm}, R2 Score = {r2_rm}")  
  
# 以AGE为自变量，MEDV为因变量进行一元线性回归分析  
X_age = df[['AGE']].values.reshape(-1, 1)  
  
# 创建并训练AGE模型  
model_age = LinearRegression()  
model_age.fit(X_age, y_medv)  
  
# 进行预测  
y_pred_age = model_age.predict(X_age)  
  
# 可视化AGE与MEDV的关系以及预测值  
plt.figure(figsize=(10, 5))  
plt.scatter(X_age, y_medv, color='blue', label='Actual MEDV')  
plt.plot(X_age, y_pred_age, color='green', linewidth=2, label='Predicted MEDV (AGE)')  
plt.xlabel('AGE')  
plt.ylabel('MEDV')  
plt.title('MEDV Prediction based on AGE')  
plt.legend()  
plt.show()
plt.close()  