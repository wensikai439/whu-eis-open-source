import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression, PoissonRegressor
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.svm import SVR
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

def logistic_increase_function(t, K, P0, r):
    t0 = 1949  # 假设1949年为起始年
    exp_value = np.exp(r * (t - t0))
    return (K * exp_value * P0) / (K + (exp_value - 1) * P0)


n = "china_peopledata.csv"
df = pd.read_csv(n, index_col=0)


df = df.T

# 将索引（年份）转换为整数
df.index = pd.to_numeric(df.index)


y = df['Total']
X = df.index.values.reshape(-1, 1)  # 只使用年份作为自变量

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.01, shuffle=False)

# 训练一元线性回归模型
lr = LinearRegression()
lr.fit(X_train, y_train)

# 训练多项式回归模型
degree=3
poly_model = make_pipeline(PolynomialFeatures(degree), LinearRegression())
poly_model.fit(X_train, y_train)

# 训练logistic回归模型
param_bounds = ([0, 0, 0], [np.inf, np.inf, 1])
popt, _ = curve_fit(logistic_increase_function, X_train.flatten(), y_train, bounds=param_bounds)

# 训练随机森林回归模型
rf = RandomForestRegressor(n_estimators=100, random_state=42)
rf.fit(X_train, y_train)



# 预测
y_pred_linear_train = lr.predict(X_train)
y_pred_linear_test = lr.predict(X_test)

y_pred_linear=lr.predict(X)


y_pred_poly_train = poly_model.predict(X_train)
y_pred_poly_test = poly_model.predict(X_test)
y_pred_poly=poly_model.predict(X)

y_pred_logistic_train = logistic_increase_function(X_train.flatten(), *popt)
y_pred_logistic_test = logistic_increase_function(X_test.flatten(), *popt)
y_pred_logistic=logistic_increase_function(X.flatten(),*popt)

y_pred_rf_train = rf.predict(X_train)
y_pred_rf_test = rf.predict(X_test)
y_pred_rf=rf.predict(X)


r2_scores = {
    'Linear Regression': (r2_score(y_train, y_pred_linear_train), r2_score(y_test, y_pred_linear_test)),
    'Polynomial Regression': (r2_score(y_train, y_pred_poly_train), r2_score(y_test, y_pred_poly_test)),
    'Logistic Regression': (r2_score(y_train, y_pred_logistic_train), r2_score(y_test, y_pred_logistic_test)),
    'Random Forest Regression': (r2_score(y_train, y_pred_rf_train), r2_score(y_test, y_pred_rf_test)),
    # 'SVM': (r2_score(y_train, y_pred_svr_train), r2_score(y_test, y_pred_svr_test)),
    # 'Poisson Regression': (r2_score(y_train, y_pred_pr_train), r2_score(y_test, y_pred_pr_test))
}


for model, scores in r2_scores.items():
    print(f"{model} R² Score - Training: {scores[0]:.4f}, Testing: {scores[1]:.4f}")


def calculate_growth_rate(values):
    growth_rates = (values[1:] - values[:-1]) / values[:-1]
    return growth_rates


models_predictions = {
    'Linear Regression': lr.predict(X),
    'Polynomial Regression': poly_model.predict(X),
    'Logistic Regression': logistic_increase_function(X.flatten(), *popt),
    'Random Forest Regression': rf.predict(X)
    # 'SVM': svr.predict(scaler.transform(X)),
    # 'Poisson Regression': pr.predict(X)
}


actual_growth_rates = calculate_growth_rate(y.values)


plt.figure(figsize=(16, 8))
plt.plot(df.index[1:], actual_growth_rates, label='Actual Growth Rate', color='blue', linewidth=2)
plt.title('Actual Population Growth Rate', fontsize=20)
plt.xlabel('Year', fontsize=16)
plt.ylabel('Growth Rate', fontsize=16)
plt.legend(fontsize=14)
plt.grid(True)
plt.xticks(range(min(df.index), max(df.index)+1, 10))
plt.tick_params(axis='both', which='major', labelsize=14)
plt.tight_layout()
plt.show()

for model_name, predictions in models_predictions.items():
    growth_rates = calculate_growth_rate(predictions)

    plt.figure(figsize=(16, 8))
    plt.plot(df.index[1:], actual_growth_rates, label='Actual Growth Rate', color='blue', linewidth=2)
    plt.plot(df.index[1:], growth_rates, label=f'{model_name} Growth Rate', linestyle='--', linewidth=2)
    plt.title(f'{model_name} Predicted Growth Rate vs Actual Growth Rate', fontsize=20)
    plt.xlabel('Year', fontsize=16)
    plt.ylabel('Growth Rate', fontsize=16)
    plt.legend(fontsize=14)
    plt.grid(True)
    plt.xticks(range(min(df.index), max(df.index)+1, 10))
    plt.tick_params(axis='both', which='major', labelsize=14)
    plt.tight_layout()
    plt.show()

# 绘制模型预测结果
models = [
    ('Linear Regression', lr, y_pred_linear),
    ('Polynomial Regression', poly_model, y_pred_poly),
    ('Logistic Regression', None, y_pred_logistic),
    ('Random Forest Regression', rf, y_pred_rf)

]

for model_name, model, y_pred in models:
    plt.figure(figsize=(16, 12))
    plt.scatter(X, y, label='Actual Data', color='blue', alpha=0.7, s=50)
    plt.plot(X, y_pred, label=f'{model_name} (R² = {r2_scores[model_name][1]:.4f})', linewidth=4)
    plt.title(f'{model_name} Model vs Actual Data', fontsize=20)
    plt.xlabel('Year', fontsize=16)
    plt.ylabel('Total Population', fontsize=16)
    plt.legend(fontsize=14)
    plt.grid(True)
    plt.xticks(range(min(X.flatten()), max(X.flatten()) + 1, 10))
    plt.tick_params(axis='both', which='major', labelsize=14)
    plt.tight_layout()
    plt.show()

# 打印logistic回归的参数
print("\nLogistic Regression Parameters:")
print(f"K (Carrying Capacity): {popt[0]:.2f}")
print(f"P0 (Initial Population): {popt[1]:.2f}")
print(f"r (Growth Rate): {popt[2]:.4f}")
