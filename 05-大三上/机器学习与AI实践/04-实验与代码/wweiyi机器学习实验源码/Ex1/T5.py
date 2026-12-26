import numpy as np
import pandas as pd
from sklearn.datasets import fetch_california_housing
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsRegressor
from sklearn.metrics import mean_squared_error,r2_score
from sklearn.tree import DecisionTreeRegressor

data = fetch_california_housing(as_frame=True)


X = data.data
y = data.target

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

knn = KNeighborsRegressor(n_neighbors=3)
knn.fit(X_train, y_train)
y_pred_knn = knn.predict(X_test)

mse_knn = mean_squared_error(y_test, y_pred_knn)
r2_knn = r2_score(y_test, y_pred_knn)
print("\n===== knn模型评估结果 =====")
print(f"均方误差 (MSE): {mse_knn:.4f}")
print(f"R² 分数: {r2_knn:.4f}")


tree = DecisionTreeRegressor(max_depth=3)
tree.fit(X_train, y_train)
y_pred_tree = tree.predict(X_test)

mse_tree = mean_squared_error(y_test, y_pred_tree)
r2_tree = r2_score(y_test, y_pred_tree)

print("\n===== 决策树模型评估结果 =====")
print(f"均方误差 (MSE): {mse_tree:.4f}")
print(f"R² 分数: {r2_tree:.4f}")

for i in range(20):
    print(f"真实值:{y_test.iloc[i]:.3f},tree预测值:{y_pred_tree[i]:.3f},knn预测值:{y_pred_knn[i]:.3f}")
