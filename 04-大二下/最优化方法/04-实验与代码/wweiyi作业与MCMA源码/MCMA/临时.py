import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt

import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体显示中文
matplotlib.rcParams['axes.unicode_minus'] = False    # 正确显示负号
import matplotlib.pyplot as plt
import matplotlib.pyplot as plt
import numpy as np

# 实验数据
displacement = [-3.5, -3.0, -2.5, -2.0, -1.5, -1.0, -0.5, 0.0,
                0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]

single_arm = [-0.076, -0.067, -0.054, -0.042, -0.037, -0.027, -0.013, -0.004,
              0.008, 0.018, 0.027, 0.038, 0.057, 0.062, 0.073]

half_bridge = [-0.152, -0.132, -0.110, -0.090, -0.068, -0.044, -0.023, -0.005,
               0.013, 0.035, 0.059, 0.081, 0.106, 0.130, 0.150]

full_bridge = [0.299, 0.252, 0.212, 0.172, 0.125, 0.081, 0.034, 0.001,
               -0.042, -0.089, -0.132, -0.168, -0.211, -0.250, -0.296]  # 注意最后一个数据可能需要验证

# 绘图设置
plt.figure(figsize=(10, 6))
plt.axvline(0, color='gray', linestyle='--', linewidth=0.8)  # 纵轴辅助线
plt.axhline(0, color='gray', linestyle='--', linewidth=0.8)  # 横轴辅助线

# 绘制曲线
plt.plot(displacement, single_arm, 's-', color='#1f77b4', linewidth=2, markersize=8, label='单臂')
plt.plot(displacement, half_bridge, 'D-', color='#ff7f0e', linewidth=2, markersize=8, label='半桥')
plt.plot(displacement, full_bridge, 'o-', color='#2ca02c', linewidth=2, markersize=8, label='全桥')

# 图例和标签
plt.title('不同电桥配置的电压-位移特性对比', fontsize=14, pad=20)
plt.xlabel('位移 (mm)', fontsize=12)
plt.ylabel('输出电压 (V)', fontsize=12)
plt.legend(loc='best', fontsize=12)

# 坐标轴范围
plt.xlim(-4, 4)
plt.ylim(-0.3, 0.35)

# 网格线
plt.grid(True, linestyle='--', alpha=0.6)

plt.tight_layout()
plt.show()