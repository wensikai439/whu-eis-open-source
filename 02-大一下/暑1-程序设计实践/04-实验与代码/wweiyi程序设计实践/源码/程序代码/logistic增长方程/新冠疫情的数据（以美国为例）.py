import numpy as np
import matplotlib.pyplot as plt
import math
import pandas as pd
from scipy.optimize import curve_fit


def logistic_increase_function(t, K, P0, r):  # 计算函数
    t0 = 19
    exp_value = np.exp(r*(t-t0))
    return (K*exp_value*P0)/(K+(exp_value-1)*P0)


n = "countrydata.csv"
data = pd.read_csv(n)

data = data[data['countryName'] == '美国']
date_list = list(data['dateId'])

date_list = list(map(lambda x: str(x), date_list))  # 将日期全部转化为字符串

confirm_list = list(data['confirmedCount'])  # 获取确诊人数的列表

time_array = np.array(range(19, len(date_list)+19))  # 短时间序列用于训练

print(len(date_list))

long_time_array = np.array(range(19, len(date_list)+190))  # 长时间序列用于预测

confirm_array = np.array(confirm_list)  # 获取长时间的确诊数据

param_bounds = ([-np.inf, 0, 0], [np.inf, np.inf, 1])  # inf代表无穷，没有上下限

popt, pcov = curve_fit(logistic_increase_function,
                       time_array, confirm_array, bounds=param_bounds)
# 这里是寻找最佳拟合函数，popt是最好的参数，pcov是协方差矩阵

print("K:capacity P0:initial_value r:increase_rate")
print(popt)

P_predict = logistic_increase_function(
    long_time_array, popt[0], popt[1], popt[2])
# 对于长时间的每个时间点进行预测

plot1 = plt.plot(time_array, confirm_array, 'b',
                 label="confimed infected people number")
plot2 = plt.plot(long_time_array, P_predict, 'r',
                 label="predict infected people number")
# 自变量、因变量、颜色、线代表什么
plt.xlabel('time')
plt.ylabel('confimed infected people number')
plt.title("America's pedemic increasing data with time")
plt.legend(loc=0)
# 添加图例，并且把图例放在最佳的地方

print(logistic_increase_function(np.array(28), popt[0], popt[1], popt[2]))
print(logistic_increase_function(np.array(29), popt[0], popt[1], popt[2]))
# 获得第二十八天，第二十九天时候的确诊总人数

plt.show()
