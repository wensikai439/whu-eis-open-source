
# -*- coding: utf-8 -*-
"""
校园平面图黄线路径测距脚本（支持鼠标交互、上传图片、显示段长与累计总长）
"""

import csv
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.image import imread
from tkinter import Tk
from tkinter.filedialog import askopenfilename

import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei']
matplotlib.rcParams['axes.unicode_minus'] = False

# 一、选择图片
root = Tk()
root.withdraw()
img_path_str = askopenfilename(
    title="请选择带比例尺的校园图片",
    filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp"), ("All files", "*.*")]
)
if not img_path_str:
    print("⚠️ 未选择文件，程序退出。")
    exit(1)

IMG_PATH = Path(img_path_str)
print(f"✔️ 你选择了文件: {IMG_PATH.name}")

# 二、读取图片
img = imread(IMG_PATH)
fig, ax = plt.subplots(figsize=(8, 10))
ax.imshow(img)
ax.set_title("① 请依次点击比例尺的两端 (例如：2000 m)")
ax.axis('off')
plt.tight_layout()

# 三、点击比例尺
print(">>> 在图中点击比例尺的两个端点（例如2000m），然后按回车")
scale_points = plt.ginput(2, timeout=-1)
if len(scale_points) < 2:
    print("未捕获到足够的点，脚本终止。")
    exit(1)

(x1, y1), (x2, y2) = scale_points
scale_px_len = np.hypot(x2 - x1, y2 - y1)
REAL_SCALE_M = 2000
meter_per_px = REAL_SCALE_M / scale_px_len
print(f"→ 比例尺像素长度 = {scale_px_len:.2f}px，对应 {REAL_SCALE_M} m")
print(f"→ 每像素 = {meter_per_px:.4f} 米\n")

ax.plot([x1, x2], [y1, y2], 'r-', linewidth=2)
ax.text(x1, y1, 'Scale Start', color='red')
ax.text(x2, y2, 'Scale End', color='red')
fig.canvas.draw()

# 四、交互式测量
print(">>> 现在开始逐段测量黄线路段（每段点击起点和终点）")
print("    按 Enter 键结束输入。\n")

segment_lengths = []
segment_points = []
seg_idx = 1
cumulative_length = 0

while True:
    ax.set_title(f"② 请点击第 {seg_idx} 段的 起点 和 终点 (Esc/Enter 结束)")
    pts = plt.ginput(2, timeout=-1)

    if len(pts) == 0:
        print("测量结束！\n")
        break
    if len(pts) < 2:
        print("⚠️ 点数不足，已忽略此段。")
        continue

    (sx, sy), (ex, ey) = pts
    px_len = np.hypot(ex - sx, ey - sy)
    real_len = px_len * meter_per_px

    segment_lengths.append(real_len)
    segment_points.append(((sx, sy), (ex, ey)))

    cumulative_length += real_len

    print(f"    第 {seg_idx:02d} 段: {real_len:.1f} m (像素 {px_len:.1f}) | 累计: {cumulative_length:.1f} m")

    mid_x = (sx + ex) / 2
    mid_y = (sy + ey) / 2
    ax.plot([sx, ex], [sy, ey], 'lime', linewidth=2)
    ax.text(
        mid_x, mid_y,
        f"{seg_idx}段\n{real_len:.1f}m\n累计{cumulative_length:.1f}m",
        color='yellow',
        ha='center', va='center',
        bbox=dict(facecolor='black', alpha=0.6, pad=2)
    )
    fig.canvas.draw()
    seg_idx += 1

# 五、输出结果 + 总长注记
if segment_lengths:
    total_len = sum(segment_lengths)
    print("\n===== 测量结果 =====")
    for i, l in enumerate(segment_lengths, 1):
        print(f"段 {i:02d}: {l:.1f} m")
    print("-------------------")
    print(f"总长度: {total_len:.1f} m")

    ax.text(
        0.98, 0.02,
        f"总长度：{total_len:.1f} m",
        transform=ax.transAxes,
        color='white',
        fontsize=12,
        ha='right',
        va='bottom',
        bbox=dict(facecolor='black', alpha=0.7, pad=5)
    )
    fig.canvas.draw()

    csv_path = IMG_PATH.with_name("measure_result.csv")
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["segment_id", "length_m"])
        for i, l in enumerate(segment_lengths, 1):
            writer.writerow([i, f"{l:.2f}"])
        writer.writerow(["total", f"{total_len:.2f}"])
    print(f"✅ 结果已保存: {csv_path}")
else:
    print("⚠️ 未测得任何线段，未生成结果文件。")

plt.show()
