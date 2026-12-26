# -*- coding: utf-8 -*-
"""
Created on Wed Mar  5 19:27:21 2025

@author: [已脱敏]
"""

import numpy as np

#定义函数
def f(x):
    x1, x2 = x
    return 100 * (x2 - x1**2)**2 + (1 - x1)**2


def grad(x):
    x1, x2 = x
    dx1 = -400 * x1 * (x2 - x1**2) - 2 * (1 - x1)
    dx2 = 200 * (x2 - x1**2)
    return np.array([dx1, dx2])


def armijo_search(xk, dk, rho=0.6, beta=0.5, limit=50):
    fk = f(xk)
    g = grad(xk)
    dk = np.array(dk)
    grad_dk = np.dot(g, dk)

    # 检查 alpha=1 是否满足条件
    alpha = 1.0
    f_new = f(xk + alpha * dk)
    if f_new <= fk + rho * alpha * grad_dk:
        return alpha

    # 初始化 alpha=beta
    alpha = beta

    for i in range(limit):
        f_new = f(xk + alpha * dk)
        # 检查当前 alpha 是否满足条件
        if f_new <= fk + rho * alpha * grad_dk:
            return alpha
        alpha *= rho

    # 如果没找到
    return alpha


x0 = np.array([1.0, -1.0])
d0 = np.array([1.0, 1.0])
rho = 0.6
beta = 0.5

alpha_k = armijo_search(x0, d0, rho, beta)
print(f"alpha_k = {alpha_k}")
