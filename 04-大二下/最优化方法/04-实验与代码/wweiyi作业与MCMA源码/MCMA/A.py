import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt

import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体显示中文
matplotlib.rcParams['axes.unicode_minus'] = False    # 正确显示负号

data = pd.DataFrame({
    # 北京时间（从早上6点到晚上7点，每半小时一个点）
    "beijing_time": ["6:00", "6:30", "7:00", "7:30", "8:00", "8:30", "9:00", "9:30", "10:00", "10:30",
                     "11:00", "11:30", "12:00", "12:30", "13:00", "13:30", "14:00", "14:30", "15:00",
                     "15:30", "16:00", "16:30", "17:00", "17:30", "18:00", "18:30", "19:00"],
    # 地面辐射强度（单位：W/m²）
    "ground_radiation": [21.132, 64.906, 155.472, 265.660, 372.830, 499.623, 587.170, 643.019,
                         688.302, 727.547, 736.604, 747.170, 750.189, 754.717, 762.264, 744.151,
                         733.585, 698.868, 653.585, 605.283, 546.415, 464.906, 377.358, 271.698,
                         125.283, 48.302, 10.566]
})


def time_to_decimal(time_str):
    h, m = map(int, time_str.split(':'))  # 拆分小时与分钟
    return h + m / 60  # 转为十进制小时

# 新增一列十进制小时
data["hour"] = data["beijing_time"].apply(time_to_decimal)

# ====================
# 天文参数设置
# ====================
latitude = np.radians(30 + 35 / 60)  # 纬度（单位转为弧度）
longitude = 114 + 19 / 60  # 经度
I0 = 1353  # 太阳常数（单位：W/m²）
day_of_year = 143  # 一年中的第几天（5月23日）

# ====================
# 太阳位置相关计算
# ====================
def calculate_declination(n):
    """计算太阳赤纬角（单位：弧度）"""
    return np.radians(23.45 * np.sin(np.radians(360 * (n - 80) / 365)))

def solar_elevation(hour):
    """根据时间计算太阳高度角（单位：弧度）"""
    time_diff = (longitude - 120) / 15  # 相对于东八区的时差修正
    true_hour = hour + time_diff  # 实际太阳时
    hour_angle = np.radians(15 * (true_hour - 12))  # 时角
    declination = calculate_declination(day_of_year)  # 太阳赤纬角

    # 计算太阳高度角的正弦值
    sin_elevation = (np.sin(latitude) * np.sin(declination) +
                     np.cos(latitude) * np.cos(declination) * np.cos(hour_angle))
    return np.arcsin(sin_elevation)  # 返回太阳高度角

# ====================
# 大气模型
# ====================
def air_mass(elevation):
    elevation_deg = np.degrees(elevation)
    with np.errstate(invalid='ignore', divide='ignore'):
        m = 1 / (np.sin(elevation) + 0.50572 * np.power(6.07995 + elevation_deg, -1.6364))
    # 如果 elevation <= 0（太阳在地平线下），认为空气质量为无穷大或直接设为0
    m = np.where(elevation > 0, m, np.inf)  # 或者设为0
    return m


def radiation_model(hour, k):
    """向量化辐射模型函数，考虑大气衰减系数k"""
    elevation = solar_elevation(hour)  # 获取太阳高度角
    # 只计算太阳在地平线上（白天）时的值
    valid_mask = elevation > 0
    m = np.where(valid_mask, air_mass(elevation), 0)  # 计算大气质量
    # 模型公式：I = I0 * exp(-k * m / 1000)
    return np.where(valid_mask, I0 * np.exp(-k * m / 1000), 0)

# ====================
# 数据筛选（剔除夜间数据）
# ====================
# 添加太阳高度角列
data["elevation"] = data["hour"].apply(solar_elevation)
# 仅保留太阳高度角大于0（白天）的数据
valid_data = data[data["elevation"] > 0]

# ====================
# 曲线拟合
# ====================
# 使用curve_fit拟合大气衰减系数k
popt, pcov = curve_fit(
    radiation_model,                        # 模型函数
    valid_data["hour"].values,             # 时间（小时）
    valid_data["ground_radiation"].values, # 实际测得的辐射强度
    p0=[0.2]                                # 初始猜测值
)
k_fitted = popt[0]                # 拟合得到的大气衰减系数k
k_error = np.sqrt(pcov[0][0])     # 拟合误差（标准差）

# ====================
# 可视化拟合结果
# ====================
hours_sim = np.linspace(6, 19, 100)  # 模拟时间点（用于绘图）
plt.figure(figsize=(10, 5))
plt.scatter(data["hour"], data["ground_radiation"], label="实测数据")  # 绘制散点图
plt.plot(hours_sim, radiation_model(hours_sim, k_fitted), 'r',
         label=f"拟合模型 (k={k_fitted:.3f}±{k_error:.3f})")  # 拟合曲线
plt.xlabel("北京时间（小时）", fontsize=12)
plt.ylabel("辐射强度（W/m^2）", fontsize=12)
plt.title("大气衰减系数拟合结果", fontsize=14)
plt.legend()
plt.grid()
plt.show()

# 打印拟合结果
print(f"拟合的大气衰减系数: {k_fitted:.4f} ± {k_error:.4f} W/(m²·km)")








# ====================
# 仰角影响的辐射模型
# ====================
def tilted_radiation(hour, k, tilt_angle_deg):
    """计算给定仰角下的光伏板接收的辐射强度"""
    elevation = solar_elevation(hour)  # 太阳高度角（弧度）
    azimuth = calculate_azimuth(hour)  # 太阳方位角（弧度）
    tilt = np.radians(tilt_angle_deg)  # 转换为弧度
    # 光伏板法向量（正南朝向，仰角 tilt）
    nx, ny, nz = 0, -np.sin(tilt), np.cos(tilt)
    # 太阳方向向量（x朝东，y朝南，z朝天）
    sx = np.cos(elevation) * np.sin(azimuth)
    sy = np.cos(elevation) * np.cos(azimuth)
    sz = np.sin(elevation)
    cos_theta = np.maximum(0, nx * sx + ny * sy + nz * sz)  # 入射角余弦
    m = np.where(elevation > 0, air_mass(elevation), 0)
    I = np.where(elevation > 0, I0 * np.exp(-k * m / 1000), 0)
    return I * cos_theta  # 计算实际入射辐射

def calculate_azimuth(hour):
    """计算太阳方位角（单位：弧度）"""
    time_diff = (longitude - 120) / 15
    true_hour = hour + time_diff
    hour_angle = np.radians(15 * (true_hour - 12))
    declination = calculate_declination(day_of_year)
    sin_azimuth = -np.sin(hour_angle) * np.cos(declination)
    cos_azimuth = (np.sin(declination) - np.sin(elevation := solar_elevation(hour)) * np.sin(latitude)) / (
        np.cos(elevation) * np.cos(latitude))
    azimuth = np.arctan2(sin_azimuth, cos_azimuth)
    return np.mod(azimuth, 2 * np.pi)  # 转换为 0~2π 范围

# ====================
# 计算三种仰角每日总接收能量（积分）
# ====================
from scipy.integrate import simpson


angles = [20, 40, 60]
tilt_results = {}
for angle in angles:
    radiation_values = tilted_radiation(hours_sim, k_fitted, angle)
    total_energy = simpson(radiation_values, hours_sim)  # 单位为 Wh/m^2
    tilt_results[angle] = total_energy

# ====================
# 绘图展示不同仰角的辐射强度曲线
# ====================
plt.figure(figsize=(10, 5))
for angle in angles:
    plt.plot(hours_sim, tilted_radiation(hours_sim, k_fitted, angle),
             label=f"仰角{angle}°，日总能量: {tilt_results[angle]:.1f} Wh/m^2")
plt.xlabel("北京时间（小时）", fontsize=12)
plt.ylabel("接收辐射强度（W/m^2）", fontsize=12)
plt.title("不同仰角下光伏板接收辐射强度", fontsize=14)
plt.legend()
plt.grid()
plt.show()

# ====================
# 打印结果
# ====================
print("不同仰角下的光伏板日总接收能量（单位：Wh/m^2）：")
for angle in angles:
    print(f"仰角 {angle}°：{tilt_results[angle]:.2f} Wh/m^2")











# ====================
# 计算 2025 年每月15日的每日最大辐射强度与总辐射能量
# ====================
monthly_results = {}

for month in range(1, 13):
    # 每月15日对应的一年中第几天
    day_of_year = pd.Timestamp(year=2025, month=month, day=15).dayofyear

    # 计算该日的太阳赤纬角（更新）
    decl = calculate_declination(day_of_year)

    # 记录每种仰角下的每日最大强度和总能量
    angle_results = {}

    for angle in angles:
        # 重新计算每天的太阳高度角和辐射
        def solar_elevation_custom(hour):
            """根据时间和当日赤纬角计算太阳高度角"""
            time_diff = (longitude - 120) / 15
            true_hour = hour + time_diff
            hour_angle = np.radians(15 * (true_hour - 12))
            sin_elevation = (np.sin(latitude) * np.sin(decl) +
                             np.cos(latitude) * np.cos(decl) * np.cos(hour_angle))
            return np.arcsin(np.clip(sin_elevation, -1.0, 1.0))

        def azimuth_custom(hour):
            """计算给定赤纬角下的方位角"""
            time_diff = (longitude - 120) / 15
            true_hour = hour + time_diff
            hour_angle = np.radians(15 * (true_hour - 12))
            elevation = solar_elevation_custom(hour)
            sin_azimuth = -np.sin(hour_angle) * np.cos(decl)
            cos_azimuth = (np.sin(decl) - np.sin(elevation) * np.sin(latitude)) / (
                np.cos(elevation) * np.cos(latitude))
            azimuth = np.arctan2(sin_azimuth, cos_azimuth)
            return np.mod(azimuth, 2 * np.pi)

        def tilted_radiation_custom(hour, k, tilt_angle_deg):
            elevation = solar_elevation_custom(hour)
            azimuth = azimuth_custom(hour)
            tilt = np.radians(tilt_angle_deg)
            nx, ny, nz = 0, -np.sin(tilt), np.cos(tilt)
            sx = np.cos(elevation) * np.sin(azimuth)
            sy = np.cos(elevation) * np.cos(azimuth)
            sz = np.sin(elevation)
            cos_theta = np.maximum(0, nx * sx + ny * sy + nz * sz)
            m = np.where(elevation > 0, air_mass(elevation), 0)
            I = np.where(elevation > 0, I0 * np.exp(-k_fitted * m / 1000), 0)
            return I * cos_theta

        # 使用统一时间采样
        hour_range = np.linspace(6, 19, 100)
        I_tilt = tilted_radiation_custom(hour_range, k_fitted, angle)
        max_I = np.max(I_tilt)
        total_energy = simpson(I_tilt, hour_range)

        angle_results[angle] = {
            "max_intensity": max_I,
            "total_energy": total_energy
        }

    # 存入总表
    monthly_results[month] = angle_results

# ====================
# 打印每月结果
# ====================
print("\n2025年每月15日，1m²光伏板在不同仰角下的最大辐射强度与总能量（单位：W/m², Wh/m²）：")
for month in range(1, 13):
    print(f"\n【{month}月15日】")
    for angle in angles:
        result = monthly_results[month][angle]
        print(f"  仰角 {angle}°：最大强度 = {result['max_intensity']:.2f} W/m²，总能量 = {result['total_energy']:.2f} Wh/m²")






# ====================
# 可视化1：月度最大辐射强度对比折线图
# ====================
plt.figure(figsize=(12, 6))
colors = ['#4CAF50', '#2196F3', '#FF5722']  # 定义三种仰角的颜色

# 提取数据
months = sorted(monthly_results.keys())
max_values = {20: [], 40: [], 60: []}
for month in months:
    for angle in [20, 40, 60]:
        max_values[angle].append(monthly_results[month][angle]['max_intensity'])

# 绘制三条折线
for angle, color in zip([20, 40, 60], colors):
    plt.plot(months, max_values[angle],
             marker='o',
             color=color,
             linewidth=2,
             label=f'仰角{angle}°')

plt.title('2025年各月最大太阳直射强度对比')
plt.xlabel('月份')
plt.ylabel('辐射强度 (W/m^2)')
plt.xticks(months, [f'{m}月' for m in months])
plt.grid(True, linestyle='--', alpha=0.5)
plt.legend()

# ====================
# 可视化2：总辐射能量堆叠柱状图
# ====================
plt.figure(figsize=(12, 6))
bar_width = 0.6
bottom = np.zeros(len(months))

# 准备数据
energy_values = {20: [], 40: [], 60: []}
for month in months:
    for angle in [20, 40, 60]:
        energy_values[angle].append(monthly_results[month][angle]['total_energy'])

# 绘制堆叠柱状图
for angle, color in zip([20, 40, 60], colors):
    plt.bar(months, energy_values[angle],
            bottom=bottom,
            width=bar_width,
            color=color,
            label=f'仰角{angle}°')
    bottom += np.array(energy_values[angle])

plt.title('2025年各月太阳直射辐射总能量分布')
plt.xlabel('月份')
plt.ylabel('总能量 (Wh/m^2)')
plt.xticks(months, [f'{m}月' for m in months])
plt.legend()

plt.tight_layout()
plt.show()




















# ================ 定义带任意方位角和仰角的辐射函数 ===================
def tilted_radiation_with_orientation(hour, k, tilt_angle_deg, azimuth_angle_deg, declination):
    elevation = solar_elevation_custom(hour, declination)
    azimuth = calculate_azimuth_custom(hour, declination)
    tilt = np.radians(tilt_angle_deg)
    azimuth_panel = np.radians(azimuth_angle_deg)

    # 光伏板法向量
    nx = np.sin(tilt) * np.sin(azimuth_panel)
    ny = np.sin(tilt) * np.cos(azimuth_panel)
    nz = np.cos(tilt)

    # 太阳方向向量
    sx = np.cos(elevation) * np.sin(azimuth)
    sy = np.cos(elevation) * np.cos(azimuth)
    sz = np.sin(elevation)

    cos_theta = np.maximum(0, nx * sx + ny * sy + nz * sz)
    m = np.where(elevation > 0, air_mass(elevation), 0)
    I = np.where(elevation > 0, I0 * np.exp(-k * m / 1000), 0)
    return I * cos_theta

# ================ 重新定义依赖赤纬角的高度角与方位角计算 =================
def solar_elevation_custom(hour, declination):
    time_diff = (longitude - 120) / 15
    true_hour = hour + time_diff
    hour_angle = np.radians(15 * (true_hour - 12))
    sin_elevation = (np.sin(latitude) * np.sin(declination) +
                     np.cos(latitude) * np.cos(declination) * np.cos(hour_angle))
    return np.arcsin(sin_elevation)

def calculate_azimuth_custom(hour, declination):
    time_diff = (longitude - 120) / 15
    true_hour = hour + time_diff
    hour_angle = np.radians(15 * (true_hour - 12))
    elevation = solar_elevation_custom(hour, declination)
    sin_azimuth = -np.sin(hour_angle) * np.cos(declination)
    cos_azimuth = (np.sin(declination) - np.sin(elevation) * np.sin(latitude)) / (
        np.cos(elevation) * np.cos(latitude))
    azimuth = np.arctan2(sin_azimuth, cos_azimuth)
    return np.mod(azimuth, 2 * np.pi)

# ================ 遍历仰角和方位角组合寻找最优角度 =================
from tqdm import tqdm

tilt_range = range(0, 91, 1)
azimuth_range = range(0, 361, 1)
hours_sim = np.linspace(6, 19, 100)

best_avg_energy = 0
best_tilt = 0
best_azimuth = 0
monthly_energies_best = []
i=0
for tilt in tqdm(tilt_range, desc="扫描仰角"):

    for azimuth in azimuth_range:
        monthly_energies = []

        for month in range(1, 13):
            day_of_year = pd.Timestamp(year=2025, month=month, day=15).dayofyear
            decl = calculate_declination(day_of_year)
            radiation_vals = tilted_radiation_with_orientation(hours_sim, k_fitted, tilt, azimuth, decl)
            energy = simpson(radiation_vals, hours_sim)
            monthly_energies.append(energy)

        avg_energy = np.mean(monthly_energies)

        if avg_energy > best_avg_energy:
            best_avg_energy = avg_energy
            best_tilt = tilt
            best_azimuth = azimuth
            monthly_energies_best = monthly_energies.copy()

# ================ 可视化全年最佳角度下的每月总能量 =================
plt.figure(figsize=(10, 5))
months = np.arange(1, 13)
plt.bar(months, monthly_energies_best)
plt.xticks(months)
plt.xlabel("月份", fontsize=12)
plt.ylabel("总接收辐射能量（Wh/m^2）", fontsize=12)
plt.title(f"全年最佳角度（仰角 {best_tilt}°，方位角 {best_azimuth}°）下每月接收能量", fontsize=14)
plt.grid(axis='y')
plt.show()

# ================ 打印结果 =================
print(f" 全年平均日接收辐射能量最大时的配置：")
print(f"   最优仰角：{best_tilt}°")
print(f"   最优方位角：{best_azimuth}°（0°为正北，90°为正东，180°为正南）")
print(f"   平均日能量：{best_avg_energy:.2f} Wh/m^2")









from mpl_toolkits.mplot3d import Axes3D
from matplotlib import cm

# 构建能量矩阵
energy_matrix = np.zeros((len(tilt_range), len(azimuth_range)))

for i, tilt in enumerate(tqdm(tilt_range, desc="构建趋势图 - 仰角")):
    for j, azimuth in enumerate(azimuth_range):
        total_energy = 0

        for month in range(1, 13):
            day_of_year = pd.Timestamp(year=2025, month=month, day=15).dayofyear
            decl = calculate_declination(day_of_year)
            radiation_vals = tilted_radiation_with_orientation(hours_sim, k_fitted, tilt, azimuth, decl)
            energy = simpson(radiation_vals, hours_sim)
            total_energy += energy

        energy_matrix[i, j] = total_energy  # 单位 Wh/m²

# 创建网格
tilt_grid, azimuth_grid = np.meshgrid(azimuth_range, tilt_range)  # 注意顺序！

# 画3D表面图
fig = plt.figure(figsize=(12, 8))
ax = fig.add_subplot(111, projection='3d')

surf = ax.plot_surface(tilt_grid, azimuth_grid, energy_matrix, cmap=cm.viridis, edgecolor='none')
ax.set_xlabel("方位角 Azimuth (°)")
ax.set_ylabel("仰角 Tilt (°)")
ax.set_zlabel("年总能量 (Wh/m²)")
ax.set_title("光伏板朝向对全年接收太阳直射辐射能量的影响", fontsize=14)
fig.colorbar(surf, shrink=0.5, aspect=10)

plt.tight_layout()
plt.show()










# 找出最优组合（最大年能量点）
max_energy = np.max(energy_matrix)
max_idx = np.unravel_index(np.argmax(energy_matrix), energy_matrix.shape)
optimal_tilt = tilt_range[max_idx[0]]
optimal_azimuth = azimuth_range[max_idx[1]]
print(f"最优仰角: {optimal_tilt}°，最优方位角: {optimal_azimuth}°，年能量: {max_energy:.2f} Wh/m²")

# 固定最优仰角，变化方位角
fixed_tilt = optimal_tilt
energy_vs_azimuth = []

for azimuth in azimuth_range:
    total_energy = 0
    for month in range(1, 13):
        day_of_year = pd.Timestamp(year=2025, month=month, day=15).dayofyear
        decl = calculate_declination(day_of_year)
        radiation_vals = tilted_radiation_with_orientation(hours_sim, k_fitted, fixed_tilt, azimuth, decl)
        total_energy += simpson(radiation_vals, hours_sim)
    energy_vs_azimuth.append(total_energy)

plt.figure(figsize=(8, 5))
plt.plot(azimuth_range, energy_vs_azimuth, color='tab:blue')
plt.xlabel("方位角 Azimuth (°)")
plt.ylabel("年总能量 (Wh/m²)")
plt.title(f"固定仰角 {fixed_tilt}° 下随方位角变化的年能量")
plt.grid(True)
plt.tight_layout()
plt.show()

# 固定方位角为180°（正南），变化仰角
fixed_azimuth = 180
energy_vs_tilt = []

for tilt in tilt_range:
    total_energy = 0
    for month in range(1, 13):
        day_of_year = pd.Timestamp(year=2025, month=month, day=15).dayofyear
        decl = calculate_declination(day_of_year)
        radiation_vals = tilted_radiation_with_orientation(hours_sim, k_fitted, tilt, fixed_azimuth, decl)
        total_energy += simpson(radiation_vals, hours_sim)
    energy_vs_tilt.append(total_energy)

plt.figure(figsize=(8, 5))
plt.plot(tilt_range, energy_vs_tilt, color='tab:green')
plt.xlabel("仰角 Tilt (°)")
plt.ylabel("年总能量 (Wh/m²)")
plt.title(f"固定方位角 {fixed_azimuth}° 下随仰角变化的年能量")
plt.grid(True)
plt.tight_layout()
plt.show()
