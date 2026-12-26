from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy import signal

BASE = Path(__file__).resolve().parent
IN = BASE / 'input'
IN.mkdir(exist_ok=True)

# 生成一个可直接跑通程序的双声道“持续音/铃声”示例。
fs = 16000
duration = 2.0
t = np.arange(int(fs*duration))/fs
env = np.exp(-0.8*t)
left = 0.70*env*np.sin(2*np.pi*440*t) + 0.25*env*np.sin(2*np.pi*880*t)
right = 0.65*env*np.sin(2*np.pi*440*t + 0.15) + 0.20*env*np.sin(2*np.pi*1320*t)
stereo = np.column_stack([left, right])
stereo = np.int16(np.clip(stereo, -1, 1)*32767)
wavfile.write(IN / 'demo_ding.wav', fs, stereo)

# 生成时变 chirp 示例，供没有 MATLAB 自带 chirp 数据时使用。
chirp_duration = 4.0
tc = np.arange(int(fs*chirp_duration))/fs
x = 0.8*signal.chirp(tc, f0=200, f1=3000, t1=chirp_duration, method='linear')
x *= signal.windows.tukey(len(x), alpha=0.05)
wavfile.write(IN / 'demo_chirp.wav', fs, np.int16(x*32767))

print('已生成 input/demo_ding.wav 和 input/demo_chirp.wav')
