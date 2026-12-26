import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import numpy as np

data = pd.read_csv('boston_house.csv')

X = data.drop('MEDV', axis=1) 
y = data['MEDV']  

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

ridge = Ridge(alpha=1.0)  
ridge.fit(X_train_scaled, y_train)

y_train_pred = ridge.predict(X_train_scaled)
y_test_pred = ridge.predict(X_test_scaled)

print("训练集得分:", ridge.score(X_train, y_train))
print("测试集得分:", ridge.score(X_test, y_test))

xx = range(0, 51)
yy = [i for i in xx]
plt.figure(figsize=(10, 5))

plt.subplot(1, 2, 1)
plt.scatter(y_train, y_train_pred, label='Training Data')
plt.scatter(y_test, y_test_pred, label='Testing Data', color='r')
plt.plot(xx, yy, color='black', label='Standards')
plt.xlabel('Actual MEDV')
plt.ylabel('Predicted MEDV')
plt.title('Data Prediction')
plt.legend()


plt.show()
