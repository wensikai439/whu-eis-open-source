import numpy as np
import matplotlib.pyplot as plt
import time


import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei']
matplotlib.rcParams['axes.unicode_minus'] = False


#实验数据
t_data = np.array([4.0000, 2.0000, 1.0000, 0.5000, 0.2500, 0.1670,
                   0.1250, 0.1000, 0.0833, 0.0714, 0.0625])
y_data = np.array([0.1957, 0.1947, 0.1735, 0.1600, 0.0844, 0.0627,
                   0.0456, 0.0342, 0.0323, 0.0235, 0.0246])


#函数
def model_function(x, t):
    numerator = x[0] * (t**2 + x[1] * t)
    denominator = t**2 + x[2] * t + x[3]
    return numerator / denominator

#最优化目标函数
def objective_function(x):
    residuals = y_data - model_function(x, t_data)
    return np.sum(residuals**2)

#数值梯度
def compute_gradient(x, h=1e-8):
    grad = np.zeros_like(x)
    for i in range(len(x)):
        x_forward = x.copy(); x_forward[i] += h
        x_backward = x.copy(); x_backward[i] -= h
        grad[i] = (objective_function(x_forward) - objective_function(x_backward)) / (2 * h)
    return grad

#数值hessian矩阵
def compute_hessian(x, h=1e-5):
    n = len(x)
    hessian = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            x_ijp = x.copy(); x_ijp[i] += h; x_ijp[j] += h
            x_ijm = x.copy(); x_ijm[i] += h; x_ijm[j] -= h
            x_jip = x.copy(); x_jip[i] -= h; x_jip[j] += h
            x_jim = x.copy(); x_jim[i] -= h; x_jim[j] -= h
            hessian[i, j] = (objective_function(x_ijp) - objective_function(x_ijm)
                             - objective_function(x_jip) + objective_function(x_jim)) / (4 * h**2)
    return hessian


#Armijo非精确线搜索
def armijo_line_search(f, xk, pk, grad_fk, alpha0=1.0, rho=0.5, c=1e-4):
    alpha = alpha0
    while f(xk + alpha * pk) > f(xk) + c * alpha * np.dot(grad_fk, pk):
        alpha *= rho
    return alpha


# 黄金分割法精确线搜索
def golden_section_search(phi, a=0, b=5, tol=1e-5, max_iter=100):
    gr = (np.sqrt(5) + 1) / 2  # 黄金比例常数
    c = b - (b - a) / gr
    d = a + (b - a) / gr

    for _ in range(max_iter):
        if abs(b - a) < tol:
            break
        if phi(c) < phi(d):
            b = d
        else:
            a = c
        c = b - (b - a) / gr
        d = a + (b - a) / gr

    return (b + a) / 2

# 最速下降法
def gradient_descent(x0, tol=1e-6, max_iter=10000):
    x = x0.copy()
    x_history = [x.copy()]

    for _ in range(max_iter):
        g = compute_gradient(x)
        g_norm = np.linalg.norm(g)
        if g_norm < tol:
            break

        d = -g

        # 使用精确线搜索（黄金分割法）
        phi = lambda alpha: objective_function(x + alpha * d)
        alpha = golden_section_search(phi, a=0, b=1)

        x = x + alpha * d
        x_history.append(x.copy())

    return x, objective_function(x), x_history



#牛顿法
def newton_method(x0, tol=1e-6, max_iter=100):
    xk = x0.copy()
    hist = [xk.copy()]
    for _ in range(max_iter):
        grad = compute_gradient(xk)
        hess = compute_hessian(xk)
        if np.linalg.norm(grad) < tol:
            break
        pk = -np.linalg.solve(hess, grad)
        xk = xk +  pk
        hist.append(xk.copy())
    return xk, objective_function(xk), hist


def wolf_line_search(f, grad_f, xk, pk, grad_k, c1=1e-4, c2=0.9, max_iter=20):
    alpha = 1.0
    phi0 = f(xk)
    phi_prime0 = np.dot(grad_k, pk)

    for _ in range(max_iter):
        x_new = xk + alpha * pk
        phi_new = f(x_new)
        grad_new = grad_f(x_new)

        if phi_new > phi0 + c1 * alpha * phi_prime0:
            alpha *= 0.5

        elif np.dot(grad_new, pk) < c2 * phi_prime0:
            alpha *= 1.1
        else:
            return alpha

    return alpha


#阻尼牛顿法
def damped_newton(x0, tol=1e-4, max_iter=1000):
    xk = x0.copy()
    hist = [xk.copy()]
    for _ in range(max_iter):
        grad = compute_gradient(xk)
        hess = compute_hessian(xk)

        # 添加正则化防止Hessian奇异
        hess += 1e-6 * np.eye(len(xk))

        if np.linalg.norm(grad) < tol:
            break

        pk = -np.linalg.solve(hess, grad)

        # 使用Wolf线搜索来计算步长
        alpha = wolf_line_search(objective_function, compute_gradient, xk, pk, grad)

        xk = xk + alpha * pk
        hist.append(xk.copy())

        if np.abs(objective_function(xk) - objective_function(hist[-2])) < tol:
            break

    return xk, objective_function(xk), hist



def bfgs(x0, tol=1e-6, max_iter=100):
    n = len(x0)
    xk = x0.copy()
    Hk = np.eye(n)
    hist = [xk.copy()]
    for _ in range(max_iter):
        grad = compute_gradient(xk)
        if np.linalg.norm(grad) < tol:
            break
        pk = -Hk @ grad
        alpha = armijo_line_search(objective_function, xk, pk, grad)
        xk_new = xk + alpha * pk
        sk = xk_new - xk
        yk = compute_gradient(xk_new) - grad
        rho = 1.0 / (yk @ sk)
        I = np.eye(n)
        Hk = (I - rho * np.outer(sk, yk)) @ Hk @ (I - rho * np.outer(yk, sk)) + rho * np.outer(sk, sk)
        xk = xk_new
        hist.append(xk.copy())
    return xk, objective_function(xk), hist


#共轭梯度法
def conjugate_gradient(x0, tol=1e-6, max_iter=1000):
    xk = x0.copy()
    rk = compute_gradient(xk)
    pk = -rk
    hist = [xk.copy()]

    for _ in range(max_iter):
        if np.linalg.norm(rk) < tol:
            break

        alpha = armijo_line_search(objective_function, xk, pk, rk)
        xk_new = xk + alpha * pk

        rk_new = compute_gradient(xk_new)

        denom = np.dot(rk, rk)
        if denom == 0:
            break
        beta = np.dot(rk_new, rk_new) / denom

        pk = -rk_new + beta * pk
        rk = rk_new
        xk = xk_new
        hist.append(xk.copy())

    return xk, objective_function(xk), hist



#lmf方法
def lmf_method(x0, tol=1e-6, max_iter=100):
    xk = x0.copy()
    mu = 1e-3
    hist = [xk.copy()]
    for _ in range(max_iter):
        fx = model_function(xk, t_data)
        r = y_data - fx
        J = np.zeros((len(t_data), len(x0)))
        h = 1e-6
        for i in range(len(x0)):
            dx = np.zeros_like(x0)
            dx[i] = h
            J[:, i] = (model_function(xk + dx, t_data) - fx) / h
        A = J.T @ J + mu * np.eye(len(x0))
        g = J.T @ r
        if np.linalg.norm(g) < tol:
            break
        pk = np.linalg.solve(A, g)
        xk = xk + pk
        hist.append(xk.copy())
    return xk, objective_function(xk), hist


#设定一个初始点，这个初始点很重要，否则收敛很慢，效果也很差
x0 = np.array([0.1, 0.1, 0.1, 0.1])
results = {}
methods = [
    ("最速下降法", gradient_descent),
    ("Newton法", newton_method),
    ("阻尼Newton法", damped_newton),
    ("BFGS", bfgs),
    ("共轭梯度法", conjugate_gradient),
    ("LMF方法", lmf_method),
]

#对每种方法求并得到结果
for name, method in methods:
    start = time.time()
    sol, val, hist = method(x0)
    duration = time.time() - start
    results[name] = (sol, val, hist, duration)
    print(f"{name}:\n  最优解: {sol}\n  残差最小值: {val:.6f}\n  迭代次数: {len(hist)-1}\n  运行时间: {duration:.4f} seconds\n")


plt.figure(figsize=(10, 6))
colors = plt.cm.tab10(np.linspace(0, 1, len(results)))
for (name, (sol, _, _, _)), color in zip(results.items(), colors):
    y_pred = model_function(sol, t_data)
    plt.plot(t_data, y_pred, label=name, color=color)

plt.plot(t_data, y_data, 'ko', label='实验数据')
plt.xlabel('t')
plt.ylabel('y')
plt.title('各种拟合方法的比较')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# 可视化收敛曲线
plt.figure(figsize=(10, 6))
for (name, (_, _, hist, _)), color in zip(results.items(), colors):
    losses = [objective_function(x) for x in hist]
    plt.plot(range(len(losses)), losses, label=name, color=color)

plt.xlabel('迭代次数')
plt.ylabel('目标函数值')
plt.title('最优化方法比较')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()