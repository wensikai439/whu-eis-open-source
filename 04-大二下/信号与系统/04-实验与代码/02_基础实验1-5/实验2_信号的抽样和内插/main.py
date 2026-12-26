from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy import signal

FONT_PATH = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
if Path(FONT_PATH).exists():
    font_manager.fontManager.addfont(FONT_PATH)
    plt.rcParams['font.family'] = font_manager.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams['axes.unicode_minus'] = False

OUT = Path(__file__).resolve().parent / 'results'
OUT.mkdir(exist_ok=True)

f0 = 6.0        # 教程指定信号频率 Hz
A = 3.0         # 教程指定幅值
T = 1.0
fs_cont = 2000.0

t_cont = np.arange(0, T, 1/fs_cont)


def source_signal(kind, t):
    """产生正弦/方波/三角波信号，基频均为6 Hz。"""
    phase = 2*np.pi*f0*t
    if kind == 'sine':
        return A*np.sin(phase)
    if kind == 'square':
        return A*signal.square(phase)
    if kind == 'triangle':
        return A*signal.sawtooth(phase, width=0.5)
    raise ValueError(kind)


def sample_signal(kind, fs_sample):
    """按指定采样率抽样。"""
    t_s = np.arange(0, T, 1/fs_sample)
    return t_s, source_signal(kind, t_s)


def sinc_interpolate(t_s, x_s, t_target, fs_sample):
    """理想带限信号的 sinc 内插。"""
    # np.sinc(z)=sin(pi*z)/(pi*z)
    kernel = np.sinc(fs_sample * (t_target[:, None] - t_s[None, :]))
    return kernel @ x_s


def single_sided_spectrum(x, fs):
    """计算单边幅度谱。"""
    n = len(x)
    win = np.hanning(n)
    X = np.fft.rfft(x * win)
    f = np.fft.rfftfreq(n, d=1/fs)
    mag = 2*np.abs(X)/np.sum(win)
    return f, mag


def plot_sampling_case(kind, fs_sample, tag, title):
    x_cont = source_signal(kind, t_cont)
    t_s, x_s = sample_signal(kind, fs_sample)
    x_rec = sinc_interpolate(t_s, x_s, t_cont, fs_sample)

    f_src, m_src = single_sided_spectrum(x_cont, fs_cont)
    f_rec, m_rec = single_sided_spectrum(x_rec, fs_cont)

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    ax = axes[0, 0]
    ax.plot(t_cont, x_cont, linewidth=1.2, label='原信号')
    ax.stem(t_s, x_s, linefmt='C1-', markerfmt='C1o', basefmt=' ', label='抽样点')
    ax.set_xlim(0, 0.5)
    ax.set_xlabel('时间 / s')
    ax.set_ylabel('幅值')
    ax.set_title(f'{title}：抽样（fs={fs_sample:g} Hz）')
    ax.grid(True, alpha=0.3)
    ax.legend()

    ax = axes[0, 1]
    ax.plot(t_cont, x_cont, linewidth=1.0, label='原信号')
    ax.plot(t_cont, x_rec, linewidth=1.1, label='sinc内插恢复')
    ax.set_xlim(0, 0.5)
    ax.set_xlabel('时间 / s')
    ax.set_ylabel('幅值')
    ax.set_title('恢复前后时域波形')
    ax.grid(True, alpha=0.3)
    ax.legend()

    ax = axes[1, 0]
    mask = f_src <= 60
    ax.plot(f_src[mask], m_src[mask], linewidth=1.2)
    ax.set_xlabel('频率 / Hz')
    ax.set_ylabel('幅度')
    ax.set_title('原信号频谱')
    ax.grid(True, alpha=0.3)

    ax = axes[1, 1]
    mask = f_rec <= 60
    ax.plot(f_rec[mask], m_rec[mask], linewidth=1.2)
    ax.set_xlabel('频率 / Hz')
    ax.set_ylabel('幅度')
    ax.set_title('抽样后内插信号频谱')
    ax.grid(True, alpha=0.3)

    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(OUT / f'{tag}.png', dpi=180)
    plt.show()
    plt.close(fig)

    return t_s, x_s, x_rec


# ---------------- 正弦信号：正常采样与欠采样 ----------------
# fmax=6 Hz，奈奎斯特要求 fs > 12 Hz；这里取30 Hz作为正常采样，8 Hz作为欠采样。
plot_sampling_case('sine', 30.0, '01_正弦_正常采样', '6 Hz正弦信号正常采样')
plot_sampling_case('sine', 8.0, '02_正弦_欠采样', '6 Hz正弦信号欠采样')

# 直接展示欠采样混叠：6 Hz 在 fs=8 Hz 下折叠为 2 Hz
_, _, x_rec_under = plot_sampling_case('sine', 8.0, '03_正弦_欠采样_混叠细节', '欠采样混叠细节')

# ---------------- 方波、三角波重复实验 ----------------
# 理想方波/三角波含多个谐波。选120 Hz作为较高采样率，便于保留较多低次谐波；
# 再用8 Hz展示严重欠采样失真。
plot_sampling_case('square', 120.0, '04_方波_较高采样率', '方波抽样与内插（较高采样率）')
plot_sampling_case('square', 8.0, '05_方波_欠采样', '方波欠采样')
plot_sampling_case('triangle', 120.0, '06_三角波_较高采样率', '三角波抽样与内插（较高采样率）')
plot_sampling_case('triangle', 8.0, '07_三角波_欠采样', '三角波欠采样')

# 输出采样率选择说明与混叠频率
alias = abs(f0 - round(f0/8.0)*8.0)
with open(OUT / '采样结论.txt', 'w', encoding='utf-8') as f:
    f.write('实验二关键结论\n')
    f.write('1. 正弦信号最高频率为6 Hz，采样定理要求 fs > 12 Hz。\n')
    f.write('2. 正常采样示例取 fs=30 Hz，可较好恢复6 Hz正弦。\n')
    f.write(f'3. 欠采样示例取 fs=8 Hz，6 Hz分量发生混叠，折叠到约 {alias:.1f} Hz。\n')
    f.write('4. 理想方波与三角波含无穷多谐波，严格意义上不存在有限采样率可无失真重构。\n')
    f.write('5. 实际采样应先限定带宽；若希望保留到第N次谐波，至少满足 fs > 2*N*f0。\n')
    f.write('6. 方波谐波约按1/n衰减、三角波约按1/n^2衰减，因此相同视觉精度下方波通常需要更高采样率。\n')

print('实验2完成，结果保存在 results/。')
