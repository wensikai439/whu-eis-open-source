import numpy as np
#使用armijo搜索求步长
def armijo(f, grad_f, x, d, alpha0=1.0, rho=0.5, max_iter=100):
    alpha = alpha0
    f_x = f(x)
    g = grad_f(x)
    gTd = np.dot(g.T, d).item()

    if gTd >= 0:
        return

    for _ in range(max_iter):
        x_new = x + alpha * d
        f_new = f(x_new)

        if f_new <= f_x + rho * alpha * gTd:
            return alpha

        alpha *= rho

    return alpha

def f(x):
    x1 = x[0, 0]
    x2 = x[1, 0]
    return 4 * x1**2 + x2**2 - 8 * x1 - 4 * x2
#手动求导
def df(x):
    x1 = x[0, 0]
    x2 = x[1, 0]
    dx1 = 8 * x1 - 8
    dx2 = 2 * x2 - 4
    return np.array([[dx1], [dx2]])

x = np.array([[0], [0]])
epsilon = 0.001
k = 0
grad = df(x)
moder = np.linalg.norm(grad)
ddf = np.array([[8, 0], [0, 2]])
#直到达到精度
while moder > epsilon:
    b = -df(x)
    d = np.linalg.solve(ddf, b)
    alpha = armijo(f, df, x, d)
    x = x + alpha * d
    k += 1
    grad = df(x)
    moder = np.linalg.norm(grad)

print('迭代次数：', k)
print('最优解为：\n', x)
print('极小值为：', f(x))