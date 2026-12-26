import numpy as np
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
    x1 = x[0,0]
    x2 = x[1,0]
    return 4*x1**2 + x2**2 - x1**2 * x2  

def df(x):
    x1 = x[0,0]
    x2 = x[1,0]
    dx1 = 8*x1 - 2*x1*x2 
    dx2 = 2*x2 - x1**2
    return np.array([[dx1], [dx2]])

def ddf(x):
    x1 = x[0,0]
    x2 = x[1,0]
    dx1x1 = 8 - 2*x2
    dx1x2 = -2*x1 
    dx2x1 = -2*x1
    dx2x2 = 2
    return np.array([[dx1x1, dx1x2], [dx2x1, dx2x2]]) 

x = np.array([[2.0], [0.0]])
epsilon = 0.001
k = 0
grad = df(x)
moder = np.linalg.norm(grad)

while moder > epsilon:
    try:
        d = np.linalg.solve(ddf(x), -grad)  
    except np.linalg.LinAlgError:
        d = -grad 
    else:
     
        gTd = np.dot(grad.T, d).item()
        if gTd >= 0:
            d = -grad  

    alpha =armijo(f, df, x, d)
    x = x + alpha * d
    grad = df(x)
    moder = np.linalg.norm(grad)
    k += 1

print('迭代次数：', k)
print('最优解为：\n', x)
print('最小值为：', f(x))

