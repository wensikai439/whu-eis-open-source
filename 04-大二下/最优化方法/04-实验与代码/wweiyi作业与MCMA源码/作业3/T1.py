import numpy as np
import matplotlib.pyplot as plt
from tqdm import tqdm
from joblib import Parallel, delayed


# 定义 sigmoid 激活函数
def activation(z):
    return 1 / (1 + np.exp(-z))


# 计算神经网络的输出
def neural_net_output(x, p, n):
    w = p[:n]
    v = p[n:2 * n]
    theta = p[2 * n:]
    z = w * x - theta
    return np.sum(v * activation(z))


#使用的最终目标函数
def trial_solution(x, p, n):
    return 2 / 5 + x * neural_net_output(x, p, n)

# 试探解的一阶导数
def derivative_trial_solution(x, p, n):
    w = p[:n]
    v = p[n:2 * n]
    theta = p[2 * n:]
    z = w * x - theta
    dNdx = np.sum(v * (activation(z) * (1 - activation(z))) * w)  # 计算导数
    return neural_net_output(x, p, n) + x * dNdx


def loss_function(p, x_vals, n):
    residuals = np.array([derivative_trial_solution(x, p, n) - (x ** 3 - trial_solution(x, p, n) / x) for x in x_vals])
    return np.sum(residuals ** 2)  # 计算残差平方和


# 计算梯度
def gradient(p, x_vals, n):
    epsilon = 1e-5
    grad = np.zeros_like(p)

    # 并行计算梯度
    grad = np.array(
        Parallel(n_jobs=-1)(delayed(lambda i: (loss_function(p + epsilon * np.eye(1, len(p), i)[0], x_vals, n) -
                                               loss_function(p - epsilon * np.eye(1, len(p), i)[0], x_vals, n)) / (
                                                          2 * epsilon))(i)
                            for i in range(len(p))))
    return grad


# Armijo 线搜索求步长
def armijo_line_search(p, d, x_vals, n, alpha=1.0, beta=0.5, sigma=1e-4):
    while loss_function(p + alpha * d, x_vals, n) > loss_function(p, x_vals, n) + sigma * alpha * np.dot(
            gradient(p, x_vals, n), d):
        alpha *= beta  # 缩小步长
    return alpha


# 精确解
def exact_solution(x):
    return x**4 / 5 + 1 / (5 * x)


# BFGS优化算法
def bfgs(x0, B0, x_vals, n, epsilon=1e-6, max_iter=5000):
    xk = x0
    Bk = B0  # 初始化Hessian矩阵的近似逆
    for _ in tqdm(range(max_iter), desc="BFGS已迭代次数"):
        grad_k = gradient(xk, x_vals, n)
        if np.linalg.norm(grad_k) <= epsilon:
            break
        dk = -np.linalg.solve(Bk, grad_k)  # 计算下降方向
        alpha_k = armijo_line_search(xk, dk, x_vals, n)  # 计算步长
        xk_new = xk + alpha_k * dk
        sk = xk_new - xk
        yk = gradient(xk_new, x_vals, n) - grad_k  # 计算梯度变化量
        if np.linalg.norm(yk) < epsilon:
            break
        Bk_sk = Bk @ sk
        sk_Bk_sk = sk.T @ Bk_sk
        yk_ykT = np.outer(yk, yk)
        yk_sk = yk.T @ sk
        Bk = Bk - np.outer(Bk_sk, Bk_sk) / sk_Bk_sk + yk_ykT / yk_sk
        xk = xk_new
    return xk


# DFP优化算法
def dfp_algorithm(f, grad_f, x0, H0, x_vals, n, epsilon=1e-6, max_iter=5000):
    x_k = x0.copy()
    H_k = H0.copy()
    for _ in tqdm(range(max_iter), desc="DFP已迭代次数"):
        grad_k = grad_f(x_k, x_vals, n)
        if np.linalg.norm(grad_k) <= epsilon:
            break
        d_k = -H_k @ grad_k  # 计算下降方向
        alpha_k = armijo_line_search(x_k, d_k, x_vals, n)  # 计算步长
        x_next = x_k + alpha_k * d_k
        grad_next = grad_f(x_next, x_vals, n)
        s_k = x_next - x_k
        y_k = grad_next - grad_k  # 计算梯度变化量
        sy_dot = np.dot(s_k, y_k)
        if abs(sy_dot) < 1e-8:
            H_next = H_k.copy()
        else:
            Hy = H_k @ y_k
            yHy = y_k @ Hy
            term1 = np.outer(Hy, Hy) / yHy if abs(yHy) >= 1e-8 else 0.0
            term2 = np.outer(s_k, s_k) / sy_dot
            H_next = H_k - term1 + term2
        x_k = x_next
        H_k = H_next.copy()
    return x_k


# 随机取20个x
x_vals = np.linspace(1, 2, 20)
n_hidden = 10  # 取10个隐藏层神经元
p0 = np.random.randn(3 * n_hidden)
B0 = np.eye(len(p0))  # BFGS 初始矩阵
H0 = np.eye(len(p0))  # DFP 初始矩阵

# 运行 BFGS 和 DFP 算法
p_opt_bfgs = bfgs(p0, B0, x_vals, n_hidden)
p_opt_dfp = dfp_algorithm(loss_function, gradient, p0, H0, x_vals, n_hidden)

# 输出计算出来的参数 P
print("BFGS的P:", p_opt_bfgs)
print("DFP的P:", p_opt_dfp)

# 计算近似解
y_bfgs = [trial_solution(x, p_opt_bfgs, n_hidden) for x in x_vals]
y_dfp = [trial_solution(x, p_opt_dfp, n_hidden) for x in x_vals]
y_exact = [exact_solution(x) for x in x_vals]

# 绘制比较图
plt.plot(x_vals, y_exact, label='Exact Solution', linestyle='dashed')
plt.plot(x_vals, y_bfgs, label='BFGS Solution')
plt.plot(x_vals, y_dfp, label='DFP Solution')
plt.legend()
plt.xlabel('x')
plt.ylabel('y')
plt.title('Compare Exact Solution with BFGS and DFP')
plt.show()
