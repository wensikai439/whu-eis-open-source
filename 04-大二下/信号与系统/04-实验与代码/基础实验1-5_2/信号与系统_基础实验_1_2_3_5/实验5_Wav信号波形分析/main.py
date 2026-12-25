from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy.io import wavfile
from scipy import signal

FONT_PATH = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
if Path(FONT_PATH).exists():
    font_manager.fontManager.addfont(FONT_PATH)
    plt.rcParams['font.family'] = font_manager.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams['axes.unicode_minus'] = False

BASE = Path(__file__).resolve().parent
IN = BASE / 'input'
OUT = BASE / 'results'
IN.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)


def pcm_to_float(x):
    """把常见PCM数据转为[-1,1]附近的浮点数。"""
    if np.issubdtype(x.dtype, np.floating):
        return x.astype(float)
    info = np.iinfo(x.dtype)
    scale = max(abs(info.min), info.max)
    return x.astype(float) / scale


def ensure_demo_audio():
    """当用户没有提供Windows ding.wav / chirp.wav时生成可运行的演示音频。"""
    demo_ding = IN / 'demo_ding.wav'
    demo_chirp = IN / 'demo_chirp.wav'
    if demo_ding.exists() and demo_chirp.exists():
        return

    fs = 16000
    duration = 2.0
    t = np.arange(int(fs*duration))/fs
    env = np.exp(-0.8*t)
    left = 0.70*env*np.sin(2*np.pi*440*t) + 0.25*env*np.sin(2*np.pi*880*t)
    right = 0.65*env*np.sin(2*np.pi*440*t + 0.15) + 0.20*env*np.sin(2*np.pi*1320*t)
    stereo = np.column_stack([left, right])
    wavfile.write(demo_ding, fs, np.int16(np.clip(stereo, -1, 1)*32767))

    chirp_duration = 4.0
    tc = np.arange(int(fs*chirp_duration))/fs
    chirp_x = 0.8*signal.chirp(tc, f0=200, f1=3000, t1=chirp_duration, method='linear')
    chirp_x *= signal.windows.tukey(len(chirp_x), alpha=0.05)
    wavfile.write(demo_chirp, fs, np.int16(chirp_x*32767))


def select_ding_file():
    """优先使用用户放入input/ding.wav的文件，其次尝试Windows系统音，再退回演示音频。"""
    candidates = [
        IN / 'ding.wav',
        IN / 'Windows Ding.wav',
        Path('C:/Windows/Media/Windows Ding.wav'),
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError('没有找到可用的ding音频。')


def select_chirp_file():
    """若input/chirp.wav存在则使用，否则使用演示chirp。"""
    candidates = [IN / 'chirp.wav']
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError('没有找到可用的chirp音频。')


def read_mono(path):
    fs, data = wavfile.read(path)
    data = pcm_to_float(data)
    channels = 1 if data.ndim == 1 else data.shape[1]
    if data.ndim > 1:
        data = data[:, 0]  # 教程要求双声道任选一个声道
    return fs, data, channels


def pad_or_cut(x, n):
    if len(x) >= n:
        return x[:n]
    return np.pad(x, (0, n-len(x)))


def fft_spectrum(x, fs, n):
    seg = pad_or_cut(x, n)
    X = np.fft.rfft(seg)
    f = np.fft.rfftfreq(n, 1/fs)
    mag = 2*np.abs(X)/n
    if len(mag) > 0:
        mag[0] /= 2
        if n % 2 == 0:
            mag[-1] /= 2
    return f, mag, X, seg


ding_path = select_ding_file()
chirp_path = select_chirp_file()

# ---------------- (1) 读入声音，选择一个声道 ----------------
fs, x, channels = read_mono(ding_path)
t = np.arange(len(x))/fs

fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(t, x, linewidth=0.8)
ax.set_xlabel('时间 / s')
ax.set_ylabel('归一化幅值')
ax.set_title(f'WAV时域波形：{ding_path.name}（读取{channels}声道，分析第1声道）')
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(OUT / '01_ding时域波形.png', dpi=180)
plt.show()
plt.close(fig)

# ---------------- (2) 1024、2048点FFT ----------------
f1024, m1024, X1024, seg1024 = fft_spectrum(x, fs, 1024)
f2048, m2048, X2048, seg2048 = fft_spectrum(x, fs, 2048)

fig, axes = plt.subplots(2, 1, figsize=(11, 8), sharex=True)
for ax, f, m, n in [(axes[0], f1024, m1024, 1024), (axes[1], f2048, m2048, 2048)]:
    mask = f <= min(5000, fs/2)
    ax.plot(f[mask], m[mask], linewidth=1.0)
    ax.set_ylabel('幅度')
    ax.set_title(f'{n}点 FFT，频率分辨率 Δf={fs/n:.3f} Hz')
    ax.grid(True, alpha=0.3)
axes[-1].set_xlabel('频率 / Hz')
fig.suptitle('1024点与2048点FFT频谱比较')
fig.tight_layout()
fig.savefig(OUT / '02_1024与2048点FFT.png', dpi=180)
plt.show()
plt.close(fig)

# IFFT：对2048点频谱反变换并与原始2048点片段比较
x_ifft = np.fft.irfft(X2048, n=2048)
t2048 = np.arange(2048)/fs
err = np.max(np.abs(seg2048 - x_ifft))

fig, ax = plt.subplots(figsize=(11, 4.5))
show = min(600, len(seg2048))
ax.plot(t2048[:show], seg2048[:show], linewidth=1.2, label='原始信号')
ax.plot(t2048[:show], x_ifft[:show], linestyle='--', linewidth=1.0, label='IFFT恢复信号')
ax.set_xlabel('时间 / s')
ax.set_ylabel('幅值')
ax.set_title(f'IFFT恢复与原信号比较（最大绝对误差 {err:.2e}）')
ax.grid(True, alpha=0.3)
ax.legend()
fig.tight_layout()
fig.savefig(OUT / '03_IFFT恢复比较.png', dpi=180)
plt.show()
plt.close(fig)

# 找幅度最大的正弦分量（排除DC）
peak_idx = 1 + np.argmax(m2048[1:])
peak_freq = f2048[peak_idx]
peak_amp = m2048[peak_idx]
peak_sine = peak_amp*np.sin(2*np.pi*peak_freq*t2048)

fig, ax = plt.subplots(figsize=(11, 4.5))
show = min(700, len(seg2048))
ax.plot(t2048[:show], seg2048[:show], linewidth=1.0, label='原始信号片段')
ax.plot(t2048[:show], peak_sine[:show], linewidth=1.0, label=f'最大分量正弦 {peak_freq:.2f} Hz')
ax.set_xlabel('时间 / s')
ax.set_ylabel('幅值')
ax.set_title('最大正弦分量与原始信号波形比较')
ax.grid(True, alpha=0.3)
ax.legend()
fig.tight_layout()
fig.savefig(OUT / '04_最大正弦分量比较.png', dpi=180)
plt.show()
plt.close(fig)

# 保存最大频率分量供试听
peak_audio = peak_sine / max(np.max(np.abs(peak_sine)), 1e-12) * 0.8
wavfile.write(OUT / '最大正弦分量.wav', fs, np.int16(peak_audio*32767))

# ---------------- (3) 时变音：连续截取1024点分析短时频谱 ----------------
fs_c, chirp_x, chirp_channels = read_mono(chirp_path)
frame_len = 1024
num_frames = len(chirp_x)//frame_len
frames = chirp_x[:num_frames*frame_len].reshape(num_frames, frame_len)
f_axis = np.fft.rfftfreq(frame_len, 1/fs_c)
frame_mag = np.abs(np.fft.rfft(frames * np.hanning(frame_len), axis=1))

# 选前、中、后4个窗口展示各自幅度谱
selected = sorted(set([0, num_frames//3, (2*num_frames)//3, num_frames-1]))
fig, axes = plt.subplots(len(selected), 1, figsize=(11, 9), sharex=True)
if len(selected) == 1:
    axes = [axes]
for ax, idx in zip(axes, selected):
    mag = frame_mag[idx]
    mask = f_axis <= min(5000, fs_c/2)
    center_time = (idx*frame_len + frame_len/2)/fs_c
    ax.plot(f_axis[mask], mag[mask], linewidth=1.0)
    ax.set_ylabel('幅度')
    ax.set_title(f'第{idx+1}个1024点窗口，中心时刻约 {center_time:.3f} s')
    ax.grid(True, alpha=0.3)
axes[-1].set_xlabel('频率 / Hz')
fig.suptitle('时变音：依次截取1024点得到的短时幅度谱')
fig.tight_layout()
fig.savefig(OUT / '05_chirp_1024点短时频谱.png', dpi=180)
plt.show()
plt.close(fig)

# 用1024点窗口组成时间-频率图，直观看频谱随时间变化
frequencies, times, Zxx = signal.stft(
    chirp_x,
    fs=fs_c,
    window='hann',
    nperseg=1024,
    noverlap=0,
    nfft=1024,
    boundary=None,
    padded=False,
)
mag_db = 20*np.log10(np.abs(Zxx) + 1e-12)
mask = frequencies <= min(5000, fs_c/2)
fig, ax = plt.subplots(figsize=(11, 5.5))
mesh = ax.pcolormesh(times, frequencies[mask], mag_db[mask, :], shading='auto')
ax.set_xlabel('时间 / s')
ax.set_ylabel('频率 / Hz')
ax.set_title(f'1024点短时傅里叶频谱图：{chirp_path.name}')
fig.colorbar(mesh, ax=ax, label='幅度 / dB')
fig.tight_layout()
fig.savefig(OUT / '06_chirp_短时傅里叶频谱图.png', dpi=180)
plt.show()
plt.close(fig)

with open(OUT / '结果摘要.txt', 'w', encoding='utf-8') as f:
    f.write('实验五结果摘要\n')
    f.write(f'持续音文件: {ding_path}\n')
    f.write(f'采样率: {fs} Hz；原文件声道数: {channels}；分析声道: 第1声道\n')
    f.write(f'1024点FFT频率分辨率: {fs/1024:.6f} Hz\n')
    f.write(f'2048点FFT频率分辨率: {fs/2048:.6f} Hz\n')
    f.write(f'IFFT最大绝对重构误差: {err:.6e}\n')
    f.write(f'2048点FFT中最大非直流正弦分量: {peak_freq:.6f} Hz，估计幅度: {peak_amp:.6f}\n')
    f.write(f'时变音文件: {chirp_path}\n')
    f.write(f'短时频谱窗口长度: 1024点；窗口数: {num_frames}\n')

print(f'实验5完成。持续音：{ding_path.name}；时变音：{chirp_path.name}')
print('结果保存在 results/。')
