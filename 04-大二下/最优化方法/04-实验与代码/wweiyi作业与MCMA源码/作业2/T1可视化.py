# -*- coding: utf-8 -*-
"""
Created on Wed Mar 19 19:29:23 2025

@author: [已脱敏]
"""

import numpy as np
import matplotlib.pyplot as plt

def armijo(f, grad_f, x, d, alpha0=1.0, rho=0.1, beta=0.5, max_iter=100):
    alpha = alpha0
    f_x = f(x)
    g = grad_f(x)
    gTd = np.dot(g.T, d).item()

    if gTd >= 0:
        return None

    for _ in range(max_iter):
        x_new = x + alpha * d
        f_new = f(x_new)

        if f_new <= f_x + rho * alpha * gTd:
            return alpha

        alpha *= beta

    return alpha

def f(x):
    x1 = x[0, 0]
    x2 = x[1, 0]
    return 4 * x1**2 + x2**2 - 8 * x1 - 4 * x2

def df(x):
    x1 = x[0, 0]
    x2 = x[1, 0]
    dx1 = 8 * x1 - 8
    dx2 = 2 * x2 - 4
    return np.array([[dx1], [dx2]])

# 初始化
x = np.array([[0.], [0.]])
epsilon = 0.001
k = 0
history = []  # 用于记录迭代历史

# 记录初始点
grad = df(x)
moder = np.linalg.norm(grad)
history.append({'x': x.copy(), 'f': f(x), 'grad_norm': moder})

ddf = np.array([[8, 0], [0, 2]])

# 优化循环
while moder > epsilon:
    b = -df(x)
    d = np.linalg.solve(ddf, b)
    alpha = armijo(f, df, x, d, 1, 0.1, 0.5)
    if alpha is None:
        break
    x = x + alpha * d
    grad = df(x)
    moder = np.linalg.norm(grad)
    history.append({'x': x.copy(), 'f': f(x), 'grad_norm': moder})
    k += 1

print('最小值为：', f(x))

# 提取历史数据
x_history = [h['x'] for h in history]
x1 = [x[0,0] for x in x_history]
x2 = [x[1,0] for x in x_history]
f_values = [h['f'] for h in history]
grad_norms = [h['grad_norm'] for h in history]

# 生成网格数据
x1_min, x1_max = min(x1)-0.5, max(x1)+0.5
x2_min, x2_max = min(x2)-0.5, max(x2)+0.5
xx1, xx2 = np.meshgrid(np.linspace(x1_min, x1_max, 400), 
                       np.linspace(x2_min, x2_max, 400))
Z = 4*xx1**2 + xx2**2 -8*xx1 -4*xx2  # 直接计算公式值

# 绘制等高线路径图
plt.figure(figsize=(10,6))
plt.contour(xx1, xx2, Z, levels=20, cmap='viridis')
plt.plot(x1, x2, 'ro-', markersize=5, linewidth=1, alpha=0.8)
plt.scatter(x1[0], x2[0], c='lime', s=100, marker='o', edgecolor='k', label='Start')
plt.scatter(x1[-1], x2[-1], c='cyan', s=200, marker='*', edgecolor='k', label='End')
plt.xlabel('x1', fontsize=12)
plt.ylabel('x2', fontsize=12)
plt.title('Optimization Trajectory', fontsize=14)
plt.legend()
plt.colorbar(label='Function Value')
plt.grid(True)

# 绘制收敛曲线
plt.figure(figsize=(12,5))

# 函数值变化
plt.subplot(1,2,1)
plt.plot(f_values, 'bo-', markersize=4)
plt.xlabel('Iteration', fontsize=10)
plt.ylabel('f(x)', fontsize=10)
plt.title('Function Value Convergence', fontsize=12)
plt.grid(True)

# 梯度模长变化
plt.subplot(1,2,2)
plt.plot(grad_norms, 'r^-', markersize=4)
plt.xlabel('Iteration', fontsize=10)
plt.ylabel('||Gradient||', fontsize=10)
plt.title('Gradient Norm Convergence', fontsize=12)
plt.yscale('log')
plt.grid(True)

plt.tight_layout()
plt.show()