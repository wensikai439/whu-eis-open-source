import numpy as np
import matplotlib.pyplot as plt


def f(x):
    """目标函数"""
    return 4 * x[0] ** 2 + x[1] ** 2 - 8 * x[0] - 4 * x[1]


def grad_f(x):
    """梯度计算"""
    return np.array([8 * x[0] - 8, 2 * x[1] - 4])


def hessian_f(x):
    """Hessian 矩阵计算"""
    return np.array([[8, 0], [0, 2]])


def exact_line_search(x, d):
    """精确线搜索求解最优步长 alpha"""
    num = -grad_f(x).T @ d
    denom = d.T @ hessian_f(x) @ d
    return num / denom  # 最优步长


def damped_newton(x0, epsilon=0.001, max_iter=50):
    """阻尼 Newton 法（使用精确线搜索）"""
    x = np.array(x0, dtype=float)
    trajectory = [x.copy()]
    k = 0

    while np.linalg.norm(grad_f(x)) > epsilon and k < max_iter:
        H = hessian_f(x)
        d = -np.linalg.inv(H) @ grad_f(x)  # 计算 Newton 方向
        alpha = exact_line_search(x, d)  # 精确线搜索计算最优步长
        x = x + alpha * d
        trajectory.append(x.copy())
        k += 1

    return x, np.array(trajectory)


def plot_contour():
    """绘制目标函数等高线及优化轨迹"""
    x1_vals = np.linspace(-2, 3, 100)
    x2_vals = np.linspace(-3, 3, 100)
    X1, X2 = np.meshgrid(x1_vals, x2_vals)
    Z = f([X1, X2])

    fig, ax = plt.subplots(figsize=(8, 6))
    cp = ax.contour(X1, X2, Z, levels=30, cmap='jet')
    plt.colorbar(cp)

    # 运行阻尼 Newton 法
    x_min, trajectory = damped_newton([0, 0])

    # 画出优化轨迹
    ax.plot(trajectory[:, 0], trajectory[:, 1], 'ro-', label="Optimization Path")
    ax.scatter(x_min[0], x_min[1], color='black', marker='x', s=100, label='Optimal Point')

    # 在最终点上标注坐标
    ax.text(x_min[0], x_min[1], f'({x_min[0]:.3f}, {x_min[1]:.3f})', fontsize=12, ha='right', color='black',
            bbox=dict(facecolor='white', alpha=0.8))

    ax.set_xlabel('$x_1$')
    ax.set_ylabel('$x_2$')
    ax.set_title('Damped Newton Method with Exact Line Search')
    ax.legend()
    plt.show()

    # 输出最小值及对应的点
    print(f"Optimal point: x = {x_min}")
    print(f"Minimum function value: f(x) = {f(x_min)}")


# 运行绘图
plot_contour()
