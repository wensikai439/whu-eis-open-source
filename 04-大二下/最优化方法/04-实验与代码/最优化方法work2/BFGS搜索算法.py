# -*- coding: utf-8 -*-
"""
Created on Thu Mar 27 21:00:53 2025

@author: HP
"""

import autograd.numpy as anp
from autograd import grad
from scipy.linalg import solve
import matplotlib.pyplot as plt
import numpy as np
import math

m = 10
n = 4

def function(p):
    obj = 0
    x = anp.linspace(1, 2, m)
    for x_i in x:
        obj += 0.4/x_i - x_i**3
        for i in range(n):
            obj += p[n+i]*(2-1/x_i) / (1+anp.exp(p[2*n+i]-p[i]*x_i)) + \
                   (x_i-1) * p[n+i]*p[i]*x_i*anp.exp(p[2*n+i]-p[i]*x_i) / \
                   (1+anp.exp(p[2*n+i]-p[i]*x_i))**2
    return obj**2

def f(x, p):
    obj = 0.4
    for i in range(n):
        obj += (x-1) * p[n+i] / (1+math.exp(p[2*n+i]-p[i]*x))
    return obj

def wolfe_powell_search(f, g, x, d):
    a, p3, p1, p, beta, delta = 1, 1e-4, 0.8, 0.5, 0.8, 0.9
    while f(x + a*d.T[0]) > f(x) + p3*((g(x)@d)[0])*a:
        a = beta if a == 1 else p*a
    b = a
    while (g(x + b*d.T[0])@d)[0] < delta*(g(x)@d)[0]:
        beta, i = b/p, 0
        b = a + (p1**i)*(beta-a)
        while f(x + b*d.T[0]) > f(x) + p3*((g(x)@d)[0])*b:
            i += 1
            b = a + (p1**i)*(beta-a)
        a = b
    return b

real_f = lambda x: (x**4)/5 + 1.0/5/x

i = 0
p = anp.ones(3*n)
B = np.eye(3*n)
g = grad(function)

while np.linalg.norm(g(p)) >= 1e-9:
    d = solve(B, -g(p).reshape(3*n, 1))
    a = wolfe_powell_search(function, g, p, d)
    s, y = -p, -g(p)
    p = p + a*d.T[0]
    s, y = p + s, g(p) + y
    if (y.reshape(1, 3*n)@s.reshape(3*n, 1))[0][0] >= 1e-10:
        B = B - B@s.reshape(3*n, 1)@s.reshape(1, 3*n)@B/(s.reshape(1, 3*n)@B@s.reshape(3*n, 1))[0][0] + \
            y.reshape(3*n, 1)@y.reshape(1, 3*n)/(y.reshape(1, 3*n)@s.reshape(3*n, 1))[0][0]
    else:
        B = 0.5*(B + B.T) + 1e-8*np.eye(len(p))
    i += 1
    print(f'迭代次数: {i}, 梯度范数: {np.linalg.norm(g(p))}')

print(f'最优解为 {p}')
print(f'总迭代次数: {i}')

plt.figure()
x = np.linspace(1, 2, 500)
plt.plot(x, real_f(x), 'r', label='real_curve')
test = [f(x, p) for x in x]
plt.plot(x, test, 'b', label='train_curve')
plt.legend()
plt.title('BFGS')
plt.show()

diff = [abs(real_f(x[i]) - test[i]) for i in range(500)]
print(f'平均误差为 {sum(diff)/500}')
