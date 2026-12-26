import pandas as pd
import numpy as np

# 加载数据文件（附件1）
data = pd.read_excel('附件1-共享单车分布统计表.xlsx')

# 将数据中'200+'替换为200，并将数据转为数值型
data.replace('200+', 200, inplace=True)
data.iloc[:, 2:] = data.iloc[:, 2:].apply(pd.to_numeric, errors='coerce')

# 估算校园内共享单车总量（以每天23:00的数据为依据）
total_bikes_per_day = data[data['时间'] == 23.0].iloc[:, 2:].sum(axis=1)
campus_total_bikes = total_bikes_per_day.mean()

print(f"估算的校园共享单车总量为: {campus_total_bikes:.2f} 辆")

# 统计不同停车点不同时间的分布
time_points = [7, 9, 12, 14, 18, 21, 23]
distribution = data[data['时间'].isin(time_points)].groupby('时间').mean().T
distribution = distribution.reindex(columns=time_points)

# 输出分布结果
distribution.columns = [f'{int(col)}:00' for col in distribution.columns]
distribution.index.name = '停车点'
print(distribution)

# 保存为Excel文件以便后续使用
distribution.to_excel('共享单车时间分布统计.xlsx')
