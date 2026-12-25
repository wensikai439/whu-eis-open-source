# -*- coding: utf-8 -*-
"""
Created on Fri Mar 28 20:13:48 2025

@author: HP
"""

import autograd.numpy as anp
from autograd import grad
import matplotlib.pyplot as plt
import numpy as np
import math

m = 10
n = 4
#p = (w,v,seita).T
def function(p):
    obj = 0
    x = anp.linspace(1, 2, m)
    for x_i in x:
        obj += 0.4/x_i - x_i**3
        for i in range(n):
            obj += p[n+i]*(2-1/x_i) / (1+anp.exp(p[2*n+i]-p[i]*x_i)) + (x_i-1) * p[n+i]*p[i]*x_i*anp.exp(p[2*n+i]-p[i]*x_i) / (1+anp.exp(p[2*n+i]-p[i]*x_i))**2
    return obj**2

def f(x, p):
    obj = 0.4
    i = int(len(p)/3)
    for i in range(i):
        obj += (x-1) * p[n+i] / (1+math.exp(p[2*n+i]-p[i]*x))
    return obj

def wolfe_powell_search(f, g, x, d):
    a = 1
    p3 = 1e-4
    p1 = 0.1
    p = 0.5
    beta = 0.8
    delta = 0.9
    while f(x + a*d.T[0]) > f(x) + p3*((g(x)@d)[0])*a:
        if a == 1:
            a = beta
        else:
            a = p*a
    b = a
    while (g(x + b*d.T[0])@d)[0] < delta*(g(x)@d)[0]:
        beta = b/p
        i = 0
        b = a + (p1**i)*(beta-a)
        while f(x + b*d.T[0]) > f(x) + p3*((g(x)@d)[0])*b:
            i += 1
            b = a + (p1**i)*(beta-a)
        a = b
    return b

real_f = lambda x: (x**4)/5 + 1.0/5/x

i = 0
p = anp.ones(3*n)
H = np.eye(3*n)       
g = grad(function)
print(f'H_{i}={H}')

while np.linalg.norm(g(p)) >= 0.000000001:
    if i != 0:
        print(f'H_{i}={H}')
    d = -H@g(p).reshape(3*n, 1)
    print(f'd_{i}={d}')
    a = wolfe_powell_search(function, g, p, d)
    print(f'a_{i}={a}')
    s = -p
    y = -g(p)
    p = p + a*d.T[0]
    s += p
    y += g(p)
    H = H - H@y.reshape(3*n, 1)@y.reshape(1, 3*n)@H/(y.reshape(1, 3*n)@H@y.reshape(3*n, 1))[0][0] + s.reshape(3*n, 1)@s.reshape(1, 3*n)/(s.reshape(1, 3*n)@y.reshape(3*n, 1))[0][0]
    i += 1

print(f'最优解为{p}')

plt.figure()
x = np.linspace(1, 2, 500)
plt.plot(x, real_f(x), 'r', label='real_curve')
test = [f(x, p) for x in x]
plt.plot(x, test, 'b', label='train_curve')
plt.legend()
plt.title('DFP')
plt.show()

d = zip(real_f(x), test)
diff = [abs(x[1]-x[0]) for x in d]
print(f'平均误差为{sum(diff)/500}')