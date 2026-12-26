import scipy.integrate as spi
import numpy as np
import matplotlib.pyplot as plt


# N为人群总数
N =330000000 #（美国人口大致为3.3亿）
# β为传染率系数
beta = 0.4 #β为传染率系数
# gamma为恢复率系数
gamma = 0.15
# Te为疾病潜伏期
Te = 14
# E_0为潜伏者的初始人数
E_0 = 10
#infected 人数
I_0 =1
# R_0为治愈者的初始人数
R_0 = 0
# S_0为易感者的初始人数
S_0 = N - E_0 - I_0 - R_0
# T为传播时间
T = 300
# INI为初始状态下的数组
INI = (S_0,E_0,I_0,R_0)

#微分方程:含有未知函数及其导数的关系式，解微分方程就是找出未知函数。
#_ 可以表示某个临时变量或者无关紧要的变量
#x[1]暴露人数 x[0]S人数 疑似和感染X[1]+X[2]
#x[2]感染人数 
#注：函数中的下划线表示忽略特定的值，但是有2个参数，与后面求解对应
def funcSEIR(inivalue,_):
 Y = np.zeros(4) #SEIR的各类人群人数
 X = inivalue
 # S易感个体变化
 Y[0] = - (beta * X[0] *( X[2])) / N
 # E潜伏个体变化 sigma一般为Te的倒数
 Y[1] = (beta * X[0] *( X[2])) / N - X[1] / Te
 # 感染
 Y[2] = X[1] / Te- gamma* X[2]
 # 治愈
 Y[3] = gamma * X[2]
 return Y



T_range = np.arange(0,T + 1) 
#类似np.range函数，但np.arange()返回的是numpy.ndarray() 
#odeint()函数是scipy库中一个数值求解微分方程的函数
#odeint()函数需要至少三个参数，第一个是微分方程函数，
#第二个是微分方程初值，
#第三个是微分的自变量。
RES = spi.odeint(funcSEIR,INI,T_range)
plt.plot(RES[:,0],color = 'darkblue',label = 'Susceptible',marker = '.')
plt.plot(RES[:,1],color = 'orange',label = 'Exposed',marker = '.')
plt.plot(RES[:,2],color = 'red',label = 'Infection',marker = '.')
plt.plot(RES[:,3],color = 'green',label = 'Recovery',marker = '.')


plt.title('“SEIR” Model describing America\'s pedemic')
plt.legend()
plt.xlabel('Day')
plt.ylabel('Number')
plt.show()