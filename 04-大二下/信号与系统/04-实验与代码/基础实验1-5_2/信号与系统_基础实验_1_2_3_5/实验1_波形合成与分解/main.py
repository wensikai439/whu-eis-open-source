from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy import signal

# 中文显示
FONT_PATH = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
if Path(FONT_PATH).exists():
    font_manager.fontManager.addfont(FONT_PATH)
    plt.rcParams['font.family'] = font_manager.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams['axes.unicode_minus'] = False

OUT = Path(__file__).resolve().parent / 'results'
OUT.mkdir(exist_ok=True)

A = 3.0          # 方波/三角波峰值幅度为3
f0 = 50.0        # Hz
fs = 10000.0     # 数值仿真采样频率
T = 10.0         # 教程要求考察 0~10 s

t = np.arange(0, T, 1/fs)


def square_series(t, max_harmonic):
    """方波傅里叶级数部分和：x(t)=2A/pi * sum_{n odd<=N} sin(2πnf0t)/n。"""
    y = np.zeros_like(t)
    for n in range(1, max_harmonic + 1, 2):
        y += np.sin(2 * np.pi * n * f0 * t) / n
    return (4 * A / np.pi) * y


def triangle_series(t, max_harmonic):
    """对称三角波傅里叶级数部分和，峰值 ±A/2。"""
    y = np.zeros_like(t)
    k = 0
    for n in range(1, max_harmonic + 1, 2):
        y += ((-1) ** k) * np.sin(2 * np.pi * n * f0 * t) / (n ** 2)
        k += 1
    return (8 * A / np.pi**2) * y


def spectrum(x, fs):
    """单边幅度谱。"""
    n = len(x)
    win = np.hanning(n)
    X = np.fft.rfft(x * win)
    f = np.fft.rfftfreq(n, 1/fs)
    mag = 2 * np.abs(X) / np.sum(win)
    return f, mag

# ---------------- (1) 方波合成 ----------------
# 教程中的几个阶段：基波；基波+三次；到9次；到19次
stages = [1, 3, 9, 19]
fig, axes = plt.subplots(len(stages), 1, figsize=(10, 10), sharex=True)
for ax, nmax in zip(axes, stages):
    y = square_series(t, nmax)
    ax.plot(t, y, linewidth=1.0)
    ax.set_xlim(0, 0.08)  # 另外提供 0~10 s 全局图；此处放大便于观察逼近过程
    ax.set_ylabel('幅值')
    ax.grid(True, alpha=0.3)
    ax.set_title(f'方波合成：奇次谐波 1~{nmax}')
axes[-1].set_xlabel('时间 / s')
fig.suptitle('方波傅里叶级数逐步逼近（50 Hz，A=3）')
fig.tight_layout()
fig.savefig(OUT / '01_方波逐步合成_局部放大.png', dpi=180)
plt.show()
plt.close(fig)

# 0~10 s 全时段图（满足教程指定观察区间）
fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(t, square_series(t, 9), linewidth=0.5)
ax.set_xlim(0, 10)
ax.set_xlabel('时间 / s')
ax.set_ylabel('幅值')
ax.set_title('前5项奇次谐波合成方波：0~10 s')
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(OUT / '02_方波前5项_0到10秒.png', dpi=180)
plt.show()
plt.close(fig)

# 吉布斯现象局部放大：理想方波与19次部分和
zoom_t = t[t <= 0.04]
approx19 = square_series(zoom_t, 19)
ideal_square = A * signal.square(2*np.pi*f0*zoom_t)
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(zoom_t, ideal_square, linestyle='--', linewidth=1.2, label='理想方波')
ax.plot(zoom_t, approx19, linewidth=1.2, label='到19次奇谐波')
ax.set_xlabel('时间 / s')
ax.set_ylabel('幅值')
ax.set_title('吉布斯现象：不连续点附近的起伏和超量')
ax.legend()
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(OUT / '03_吉布斯现象.png', dpi=180)
plt.show()
plt.close(fig)

# ---------------- (2) 三角波合成 ----------------
tri_stages = [1, 3, 9, 19]
fig, axes = plt.subplots(len(tri_stages), 1, figsize=(10, 10), sharex=True)
for ax, nmax in zip(axes, tri_stages):
    y = triangle_series(t, nmax)
    ax.plot(t, y, linewidth=1.0)
    ax.set_xlim(0, 0.08)
    ax.set_ylabel('幅值')
    ax.grid(True, alpha=0.3)
    ax.set_title(f'三角波合成：奇次谐波 1~{nmax}')
axes[-1].set_xlabel('时间 / s')
fig.suptitle('三角波傅里叶级数逐步逼近（50 Hz，峰值3）')
fig.tight_layout()
fig.savefig(OUT / '04_三角波逐步合成.png', dpi=180)
plt.show()
plt.close(fig)

# ---------------- (3) 方波、三角波频谱比较 ----------------
# 取1秒整数周期，避免频谱泄漏；用理想波形便于直接比较谐波衰减
one_sec_t = np.arange(0, 1.0, 1/fs)
sq = A * signal.square(2*np.pi*f0*one_sec_t)
tri = A * signal.sawtooth(2*np.pi*f0*one_sec_t, width=0.5)
f_sq, m_sq = spectrum(sq, fs)
f_tri, m_tri = spectrum(tri, fs)
mask = f_sq <= 1000
fig, ax = plt.subplots(figsize=(11, 5))
ax.stem(f_sq[mask], m_sq[mask], linefmt='C0-', markerfmt='C0.', basefmt=' ', label='方波')
ax.stem(f_tri[mask], m_tri[mask], linefmt='C1-', markerfmt='C1.', basefmt=' ', label='三角波')
ax.set_xlabel('频率 / Hz')
ax.set_ylabel('单边幅度')
ax.set_title('方波与三角波幅度谱比较')
ax.set_xlim(0, 1000)
ax.grid(True, alpha=0.25)
ax.legend()
fig.tight_layout()
fig.savefig(OUT / '05_方波三角波频谱比较.png', dpi=180)
plt.show()
plt.close(fig)

# 输出前5个奇次谐波理论系数，便于验收说明
with open(OUT / '谐波系数.txt', 'w', encoding='utf-8') as f:
    f.write('方波与三角波奇次谐波理论幅度（A=3，f0=50 Hz）\n')
    f.write('n\t方波幅度 4A/(πn)\t三角波幅度 |8A/(π²n²)|\n')
    for n in [1, 3, 5, 7, 9]:
        sq_amp = 4*A/(np.pi*n)
        tri_amp = abs(8*A/(np.pi**2*n**2))
        f.write(f'{n}\t{sq_amp:.6f}\t\t{tri_amp:.6f}\n')

print('实验1完成，结果保存在 results/。')
