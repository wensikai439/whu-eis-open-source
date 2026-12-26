import numpy as np
import time
from math import sqrt
import matplotlib
import matplotlib.pyplot as plt
matplotlib.rcParams['font.sans-serif'] = ['SimHei']
matplotlib.rcParams['axes.unicode_minus'] = False


def f(x):
    x1, x2, x3 = x
    return (x1 - 1)**2 + (x1 - x2)**2 + (x2 - x3)**4


def g(x):
    x1, x2, x3 = x
    return x1 * (1 + x2**2) + x3**4 - 4 - 3 * sqrt(2)


def fg_grad(x):
    x1, x2, x3 = x
    f_val = (x1 - 1)**2 + (x1 - x2)**2 + (x2 - x3)**4
    g_val = x1 * (1 + x2**2) + x3**4 - 4 - 3 * sqrt(2)
    df = np.zeros_like(x)
    df[0] = 2 * (x1 - 1) + 2 * (x1 - x2)
    df[1] = -2 * (x1 - x2) + 4 * (x2 - x3)**3
    df[2] = -4 * (x2 - x3)**3

    dg = np.zeros_like(x)
    dg[0] = 1 + x2**2
    dg[1] = 2 * x1 * x2
    dg[2] = 4 * x3**3

    return f_val, g_val, df, dg



# BFGS
def bfgs_minimize(func, grad_func, x0, max_iter=200, tol=1e-8):
    x = x0.copy().astype(float)
    n = len(x)
    H = np.eye(n)                      # 初始 Hessian 近似
    for k in range(max_iter):
        grad = grad_func(x)
        if np.linalg.norm(grad) < tol:
            return x, k + 1            # 收敛
        p = -H @ grad                  # 牛顿方向
        alpha = 1.0
        c1 = 1e-4
        while func(x + alpha * p) > func(x) + c1 * alpha * grad @ p:
            alpha *= 0.5
            if alpha < 1e-8:           # 线搜索失败，强行退出
                break
        s = alpha * p
        x_new = x + s
        y = grad_func(x_new) - grad
        if y @ s > 1e-10:              # 满足曲率条件才更新 H
            rho = 1.0 / (y @ s)
            V = np.eye(n) - rho * np.outer(s, y)
            H = V @ H @ V.T + rho * np.outer(s, s)
        x = x_new
    return x, max_iter                 # 未收敛则返回最大迭代


# 外点罚函数法
def exterior_penalty(x0, r0=1.0, beta=10, tol=1e-6):
    x = x0.copy()
    total_iter, history = 0, []
    start = time.time()
    r = r0
    while True:
        # 构造带罚项的函数及梯度
        def F(z):
            return f(z) + r * g(z)**2

        def grad_F(z):
            _, g_val, df, dg = fg_grad(z)
            return df + 2 * r * g_val * dg

        x, inner_iter = bfgs_minimize(F, grad_F, x, tol=1e-8)
        total_iter += inner_iter
        f_val, g_val, *_ = fg_grad(x)
        history.append((r, x.copy(), f_val, g_val, total_iter))
        if abs(g_val) < tol:
            break
        r *= beta                       # 加大罚因子
    elapsed = time.time() - start
    return x, f_val, total_iter, elapsed, history


# 拉格朗日乘子
def augmented_lagrangian(x0, lam0=0.0, mu0=10.0, tol=1e-6, max_outer=20):
    lam, mu, x = lam0, mu0, x0.copy()
    total_iter, history = 0, []
    start = time.time()
    for _ in range(max_outer):
        def L(z):
            return f(z) + lam * g(z) + 0.5 * mu * g(z)**2

        def grad_L(z):
            _, g_val, df, dg = fg_grad(z)
            return df + (lam + mu * g_val) * dg

        x, inner_iter = bfgs_minimize(L, grad_L, x, tol=1e-8)
        total_iter += inner_iter
        f_val, g_val, *_ = fg_grad(x)
        history.append((mu, lam, x.copy(), f_val, g_val, total_iter))
        if abs(g_val) < tol:
            break
        lam += mu * g_val               # 更新乘子
        mu *= 10                        # 加大罚因子
    elapsed = time.time() - start
    return x, f_val, total_iter, elapsed, history


if __name__ == "__main__":
    x0 = np.array([2.0, 2.0, 2.0])     # 可行初始点

    # 外点罚函数法
    x_pen, f_pen, it_pen, t_pen, hist_pen = exterior_penalty(x0)

    # 拉格朗日乘子
    x_aug, f_aug, it_aug, t_aug, hist_aug = augmented_lagrangian(x0)

    print("外点罚函数法:")
    print("  迭代次数 = %-4d  耗时 = %.4fs" % (it_pen, t_pen))
    print("  最优解   =", x_pen)
    print("  f(x*)    =", f_pen)
    print()
    print("拉格朗日乘子法:")
    print("  迭代次数 = %-4d  耗时 = %.4fs" % (it_aug, t_aug))
    print("  最优解   =", x_aug)
    print("  f(x*)    =", f_aug)



