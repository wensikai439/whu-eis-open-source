# -*- coding: utf-8 -*-
"""
Created on Wed Mar  5 16:05:45 2025

@author: [已脱敏]
"""
import numpy as np

# 定义函数


def phi(alpha):
    result = 1 - alpha * np.exp(-alpha * alpha)
    return result


# 给定初始区间
a, b = 0, 1

lamb = a + 0.382 * (b-a)
mu = a + 0.618 * (b-a)

epsilon = 0.01

xbar = 0


# 精度要求，如果精度小于epsilon就退出
while b - a > epsilon:
    xbar = (a+b)/2

    # 不同的情况选择不同的操作
    if phi(lamb) > phi(mu):
        a = lamb
        b = b
        lamb = mu
        mu = a+0.618*(b-a)
    else:
        a = a
        b = mu
        mu = lamb
        lamb = a+0.382*(b-a)


# 最后得出函数结果
print(phi((a+b)/2))
