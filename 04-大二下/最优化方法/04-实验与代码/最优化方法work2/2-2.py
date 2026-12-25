import autograd.numpy as np
import matplotlib.pyplot as plt
from autograd import grad

# 定义目标函数
def func(x1, x2):
    # 限制 x1 和 x2 的值范围，避免数值溢出
    x1 = np.clip(x1, -10, 10)
    x2 = np.clip(x2, -10, 10)
    return 4 * x1**2 + x2**2 - x2 * x1**2

# 计算梯度
def grad_f(x1, x2):
    df_dx = grad(func, 0)
    df_dy = grad(func, 1)
    return np.array([df_dx(x1, x2), df_dy(x1, x2)])

# 计算 Hessian 矩阵
def hessian_f(x1, x2):
    df_dx = grad(func, 0)
    df_dy = grad(func, 1)
    df_dxx = grad(df_dx, 0)
    df_dxy = grad(df_dx, 1)
    df_dyy = grad(df_dy, 1)
    df_dyx = grad(df_dy, 0)
    return np.array([[df_dxx(x1, x2), df_dxy(x1, x2)], [df_dyx(x1, x2), df_dyy(x1, x2)]])

# Armijo 线性搜索计算步长
def armijo_line_search(x, d, grad_val, rho=0.5, c=1e-4, max_alpha=1.0):
    alpha = 1.0  # 初始步长
    while alpha > max_alpha:
        # 确保目标函数满足 Armijo 条件
        if func(x[0] + alpha * d[0], x[1] + alpha * d[1]) > func(x[0], x[1]) + c * alpha * np.dot(grad_val, d):
            alpha *= rho
        else:
            break
    return alpha

# 混合牛顿-最速下降法
def newton_fastest_descent_mixing_method(x0, e=0.001, max_alpha=1.0):
    x = x0
    path = [x.copy()]
    a = 0  # 迭代次数
    while True:
        grad_val = grad_f(x[0], x[1])
        hessian_val = hessian_f(x[0], x[1])
        if np.linalg.norm(grad_val) < e:
            break
        # 当梯度较小时使用牛顿法，否则使用最速下降法
        if np.linalg.norm(grad_val) < 1:
            d = -np.linalg.solve(hessian_val, grad_val)
        else:
            d = -grad_val
        alpha = armijo_line_search(x, d, grad_val, max_alpha=max_alpha)  # 使用 Armijo 线性搜索计算步长
        x = x + alpha * d
        path.append(x.copy())
        a += 1
    return x, func(x[0], x[1]), a, np.array(path)

# 运行优化算法
x0 = np.array([0.5, 0.5])  # 使用较小的初始值
optimal_solution, minimum, iteration_count, path = newton_fastest_descent_mixing_method(x0)

# 输出结果
print(f"Total iterations: {iteration_count}")
print(f"最优解: {optimal_solution}")
print(f"最小值: {minimum}")

# 创建网格
x_vals = np.linspace(-2, 3, 100)
y_vals = np.linspace(-2, 3, 100)
X, Y = np.meshgrid(x_vals, y_vals)
Z = func(X, Y)

# 绘制等高线图
plt.figure(figsize=(8, 6))
plt.contour(X, Y, Z, levels=30, cmap='viridis')
plt.plot(path[:, 0], path[:, 1], 'ro-', markersize=4, label="Optimization Path")
plt.scatter(optimal_solution[0], optimal_solution[1], color='red', s=100, edgecolors='black', label='Optimal Point')
plt.xlabel("x")
plt.ylabel("y")
plt.title("Optimization Path using Newton-Steepest Descent Mix with Armijo Line Search")
plt.legend()
plt.show()
