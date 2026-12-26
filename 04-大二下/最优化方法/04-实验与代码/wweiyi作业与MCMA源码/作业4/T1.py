import numpy as np
import time

#目标函数
def f(x):
    return np.sum(np.exp(x) - x)

#目标函数的导数
def grad_f(x):
    return np.exp(x) - 1

#Wolfe线搜索
def line_search(f, grad_f, x, d, c1=1e-4, c2=0.1, max_iter=100):
    alpha = 1.0
    fx = f(x)
    gx = grad_f(x)
    gd = np.dot(gx, d)
    alpha_prev = 0
    f_prev = fx
    g_prev = gd

    for _ in range(max_iter):
        x_new = x + alpha * d
        fx_new = f(x_new)
        if fx_new > fx + c1 * alpha * gd or (fx_new >= f_prev and _ > 0):
            return zoom(alpha_prev, alpha, f, grad_f, x, d, c1, c2)

        gx_new = grad_f(x_new)
        gd_new = np.dot(gx_new, d)
        if abs(gd_new) <= -c2 * gd:
            return alpha
        if gd_new >= 0:
            return zoom(alpha, alpha_prev, f, grad_f, x, d, c1, c2)

        alpha_prev, alpha = alpha, min(2 * alpha, 1e4)
        f_prev = fx_new
        g_prev = gd_new

    return alpha

#二分法结合wolfe线搜索求步长
def zoom(a_lo, a_hi, f, grad_f, x, d, c1, c2, max_iter=100):
    for _ in range(max_iter):
        alpha = (a_lo + a_hi) / 2
        x_new = x + alpha * d
        fx = f(x_new)
        fx_lo = f(x + a_lo * d)
        gx = grad_f(x_new)
        gd = np.dot(gx, d)

        if fx > f(x) + c1 * alpha * np.dot(grad_f(x), d) or fx >= fx_lo:
            a_hi = alpha
        else:
            if abs(gd) <= -c2 * np.dot(grad_f(x), d):
                return alpha
            if gd * (a_hi - a_lo) >= 0:
                a_hi = a_lo
            a_lo = alpha
    return alpha


#共轭梯度方法框架
def conjugate_gradient(x0, f, grad_f, method='PRP', max_iter=10000, tol=1e-6):
    x = x0.copy()
    g = grad_f(x)
    d = -g
    iterations = 0
    start_time = time.time()

    for _ in range(max_iter):
        g_norm = np.linalg.norm(g)
        if g_norm < tol:
            break

        # 计算搜索方向
        alpha = line_search(f, grad_f, x, d)
        x_new = x + alpha * d
        g_new = grad_f(x_new)

        # 计算beta
        if method == 'FR':
            beta = np.dot(g_new, g_new) / np.dot(g, g)
        elif method == 'PRP':
            beta = np.dot(g_new, g_new - g) / np.dot(g, g)
        elif method == 'PRP+':
            beta_prp = np.dot(g_new, g_new - g) / np.dot(g, g)
            beta = max(beta_prp, 0)
        elif method == 'CD':
            beta = np.dot(g_new, g_new) / (-np.dot(d, g))
        elif method == 'DY':
            beta = np.dot(g_new, g_new) / np.dot(d, g_new - g)
        else:
            raise ValueError("Unknown method")

        d = -g_new + beta * d
        x, g = x_new, g_new
        iterations += 1

    runtime = time.time() - start_time

    # 验证最优解和最小值
    x_opt = np.zeros_like(x)
    error_x = np.linalg.norm(x - x_opt)
    error_f = abs(f(x) - len(x))  # 理论最小值为n

    print(f"\n=== {method}方法验证结果 ===")
    print(f"解与理论最优解的误差: {error_x:.4e}")
    print(f"函数值与理论最小值的误差: {error_f:.4e}")
    print(f"函数值: {f(x):.4e}")

    return iterations, runtime


def run(n_values=[100, 1000, 10000]):
    methods = ['PRP', 'FR', 'PRP+', 'CD', 'DY']

    for n in n_values:
        print(f"\n\n===== 测试规模n={n} =====")
        x0 = np.array([(i + 1) / n for i in range(n)])  # 初始点构造：[1/n, 2/n, ..., 1]

        results = {}
        for method in methods:
            np.random.seed(0)  # 确保初始点一致
            iterations, runtime = conjugate_gradient(x0, f, grad_f, method=method)
            results[method] = (iterations, runtime)

        print(f"\n=== 性能比较 (n={n}) ===")
        print("方法   | 迭代次数 | 运行时间(s)")
        print("-----------------------------")
        for method in methods:
            its, t = results[method]
            print(f"{method:5} | {its:8} | {t:.4f}")


if __name__ == "__main__":
    run(n_values=[100, 1000, 10000])  # 可修改测试的n值