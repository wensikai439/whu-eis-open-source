import matplotlib.pyplot as plt
import autograd.numpy as np
from autograd import grad

def func(x1, x2):   # 定义目标函数
    return 4 * x1**2 + x2**2 - x2 * x1**2

def grad_f(x1, x2):  # 计算梯度
    df_dx = grad(func, 0)
    df_dy = grad(func, 1)
    return np.array([df_dx(x1, x2), df_dy(x1, x2)])

def hessian_f(x1, x2):  # 计算 Hessian 矩阵
    df_dx = grad(func, 0)
    df_dy = grad(func, 1)
    df_dxx = grad(df_dx, 0)
    df_dxy = grad(df_dx, 1)
    df_dyy = grad(df_dy, 1)
    df_dyx = grad(df_dy, 0)
    return np.array([[df_dxx(x1, x2), df_dxy(x1, x2)],
                     [df_dyx(x1, x2), df_dyy(x1, x2)]])

def newton_fastest_descent_mixing_methon(x0, e=0.001):
    """混合牛顿-最速下降法"""
    x = np.array(x0)
    trajectory = [x.copy()]  # 记录优化路径
    iteration_count = 0  # 迭代次数

    while True:
        grad_val = grad_f(x[0], x[1])
        hessian_val = hessian_f(x[0], x[1])

        # 终止条件
        if np.linalg.norm(grad_val) < e:
            break

        # 判断 Hessian 是否可逆
        if np.linalg.norm(grad_val) < 1 and np.linalg.det(hessian_val) != 0:
            d = -np.linalg.solve(hessian_val, grad_val)  # 牛顿方向
        else:
            d = -grad_val  # 最速下降方向

        # 计算步长
        alpha = -(grad_val.T @ d) / (d.T @ hessian_val @ d) if np.dot(d, hessian_val @ d) > 0 else 0.1

        # 打印步长和当前迭代点
        print(f"Iteration {iteration_count + 1}: step size alpha = {alpha:.6f}, x = {x}")

        x = x + alpha * d
        trajectory.append(x.copy())  # 记录轨迹
        iteration_count += 1

    return x, func(x[0], x[1]), iteration_count, np.array(trajectory)

# 初始化
x0 = np.array([2.0, 0.0])
optimal_solution, minimum, iteration_count, trajectory = newton_fastest_descent_mixing_methon(x0)

# 输出最终结果
print(f"Total iterations: {iteration_count}")
print(f"Optimal point: {optimal_solution}")
print(f"Minimum function value: {minimum}")

# 创建网格
x_vals = np.linspace(-2, 3, 100)
y_vals = np.linspace(-2, 3, 100)
X, Y = np.meshgrid(x_vals, y_vals)
Z = func(X, Y)

# 绘制等高线图
plt.figure(figsize=(8, 6))
plt.contour(X, Y, Z, levels=30, cmap='viridis')
plt.plot(trajectory[:, 0], trajectory[:, 1], 'ro-', markersize=4, label="Optimization Path")
plt.scatter(optimal_solution[0], optimal_solution[1], color='red', s=100, edgecolors='black', label="Optimal Point")


# 添加文本注释
plt.text(optimal_solution[0], optimal_solution[1],
         f'({optimal_solution[0]:.2f}, {optimal_solution[1]:.2f})',
         fontsize=12, color='black', ha='right', va='bottom',
         bbox=dict(facecolor='white', alpha=0.6, edgecolor='black'))

plt.xlabel("x")
plt.ylabel("y")
plt.title(f"Optimization Path using Newton-Steepest Descent Mix (Iter: {iteration_count})")
plt.legend()
plt.show()
