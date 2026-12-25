"""实验5第(1)部分：Python中录音/播放WAV的示例。

需要额外安装：pip install sounddevice scipy
此脚本不是 main.py 的必需依赖；没有麦克风/扬声器时不影响频谱实验。
"""
from pathlib import Path
import numpy as np
from scipy.io import wavfile

try:
    import sounddevice as sd
except ImportError as exc:
    raise SystemExit('请先安装 sounddevice：pip install sounddevice') from exc

FS = 16000
DURATION = 3.0
OUT = Path(__file__).resolve().parent / 'input' / 'recorded.wav'

print(f'开始录音 {DURATION:.1f} 秒，采样率 {FS} Hz...')
audio = sd.rec(int(DURATION*FS), samplerate=FS, channels=1, dtype='float32')
sd.wait()
print('录音完成。')

wavfile.write(OUT, FS, np.int16(np.clip(audio[:, 0], -1, 1)*32767))
print(f'已保存：{OUT}')

print('开始播放...')
sd.play(audio[:, 0], FS)
sd.wait()
print('播放完成。')
