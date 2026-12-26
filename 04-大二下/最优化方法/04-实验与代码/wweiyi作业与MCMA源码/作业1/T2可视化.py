import numpy as np
import matplotlib.pyplot as plt

def f(x):
    """Rosenbrock function"""
    return 100*(x[1]-x[0]**2)**2 + (1-x[0])**2

def grad(x):
    """Gradient of Rosenbrock function"""
    return np.array([-400*x[0]*(x[1]-x[0]**2) - 2*(1-x[0]),
                     200*(x[1]-x[0]**2)])

def armijo_search(xk, dk, rho=0.6, beta=0.5, max_iter=50):
    """带路径记录的Armijo线搜索"""
    fk = f(xk)
    gk = grad(xk)
    grad_dk = np.dot(gk, dk)
    
    alpha = 1.0
    path = [xk.copy()]
    
    # 尝试α=1
    if f(xk + alpha*dk) <= fk + rho*alpha*grad_dk:
        return alpha, path
    
    # 回溯搜索
    alpha = beta
    for _ in range(max_iter):
        new_x = xk + alpha*dk
        path.append(new_x.copy())
        if f(new_x) <= fk + rho*alpha*grad_dk:
            return alpha, path
        alpha *= rho
    return alpha, path

def gradient_descent_with_armijo(x0, max_iter=50, tol=1e-6):
    """带Armijo线搜索的梯度下降"""
    x = x0.copy()
    trajectory = [x.copy()]
    
    for _ in range(max_iter):
        d = -grad(x)  # 下降方向
        alpha, path = armijo_search(x, d)
        x = x + alpha*d
        trajectory.append(x.copy())
        
        if np.linalg.norm(grad(x)) < tol:
            break
    
    return np.array(trajectory)

# 生成等高线背景
x1 = np.linspace(-2, 2, 400)
x2 = np.linspace(-1, 3, 400)
X1, X2 = np.meshgrid(x1, x2)
Z = f([X1, X2])

# 运行优化算法
trajectory = gradient_descent_with_armijo(x0=np.array([1.0, -1.0]))

# 创建画布
plt.figure(figsize=(12, 8))

# 绘制等高线 (使用对数刻度显示细节)
contour = plt.contour(X1, X2, Z, levels=np.logspace(0, 5, 35), cmap='viridis', alpha=0.6)
plt.clabel(contour, inline=True, fontsize=8)

# 绘制优化路径
plt.plot(trajectory[:,0], trajectory[:,1], 'o-', markersize=8, 
         markerfacecolor='red', markeredgecolor='black', linewidth=2, 
         color='darkred', label='Optimization Path')

# 标注关键点
plt.scatter(trajectory[0,0], trajectory[0,1], s=200, c='green', 
            edgecolor='black', zorder=5, label='Start (1.0, -1.0)')
plt.scatter(trajectory[-1,0], trajectory[-1,1], s=200, c='blue', 
            edgecolor='black', zorder=5, label=f'End ({trajectory[-1,0]:.2f}, {trajectory[-1,1]:.2f})')

# 添加箭头指示方向
for i in range(1, len(trajectory)):
    dx = trajectory[i,0] - trajectory[i-1,0]
    dy = trajectory[i,1] - trajectory[i-1,1]
    plt.arrow(trajectory[i-1,0], trajectory[i-1,1], dx*0.9, dy*0.9, 
              head_width=0.05, head_length=0.1, fc='darkred', ec='darkred')

# 标注算法信息
plt.text(1.2, -0.8, f'Total Steps: {len(trajectory)-1}', fontsize=12,
         bbox=dict(facecolor='white', alpha=0.8))

# 设置图形参数
plt.title("2D Optimization Path with Armijo Line Search", fontsize=14)
plt.xlabel("x1", fontsize=12)
plt.ylabel("x2", fontsize=12)
plt.grid(alpha=0.3)
plt.legend(loc='upper right')
plt.colorbar(contour, label='Function Value (log scale)')
plt.axis('equal')
plt.xlim(-0.5, 1.5)
plt.ylim(-1.5, 2.0)

plt.show()