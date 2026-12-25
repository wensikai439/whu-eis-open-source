# 实验五：Wav 信号的波形分析

## 1. 实验目的

巩固傅里叶变换和反变换；从时域、频域观察声音信号；利用短时傅里叶变换观察非平稳信号的频谱随时间变化。

## 2. Python 与教程 MATLAB 函数的对应关系

教程列举 `wavread / wavrecord / wavplay / fft / ifft`。Python程序采用：

- WAV读取：`scipy.io.wavfile.read`
- WAV保存：`scipy.io.wavfile.write`
- 录音/播放：`sounddevice.rec / sounddevice.play`（见 `audio_io_demo.py`，可选）
- FFT：`numpy.fft.rfft`
- IFFT：`numpy.fft.irfft`
- 短时傅里叶变换：`scipy.signal.stft`

## 3. 输入文件说明

教程要求读取 Windows 系统目录下的 `ding.wav`（双声道任选一个声道）。为保证程序在任意电脑上都能直接运行，目录中附带了 `input/demo_ding.wav`。

**正式验收时建议：**把你电脑中的 Windows Ding 声音复制到：

```text
input/ding.wav
```

程序会优先读取它；若不存在，才使用 `demo_ding.wav`。

教程还要求 MATLAB 的 `load chirp` 时变音。Python环境没有完全相同的内置数据文件，因此程序支持：

```text
input/chirp.wav
```

如果没有该文件，会使用 `scipy.signal.chirp` 生成 `demo_chirp.wav`，用于完成同样的“频率随时间变化”的短时频谱观察。这个替代只用于保证 Python 程序可运行，README 中明确标记，不冒充 MATLAB 原始数据。

## 4. 工程目录

```text
实验5_Wav信号波形分析/
├─ main.py
├─ prepare_demo_audio.py
├─ audio_io_demo.py
├─ README.md
├─ input/
│  ├─ demo_ding.wav
│  └─ demo_chirp.wav
└─ results/
   ├─ 01_ding时域波形.png
   ├─ 02_1024与2048点FFT.png
   ├─ 03_IFFT恢复比较.png
   ├─ 04_最大正弦分量比较.png
   ├─ 05_chirp_1024点短时频谱.png
   ├─ 06_chirp_短时傅里叶频谱图.png
   ├─ 最大正弦分量.wav
   └─ 结果摘要.txt
```

## 5. 实验内容第(2)部分：持续音频谱分析详细步骤

1. 读取 WAV 文件；若为双声道，选择第1声道进行分析。
2. 绘制声音的时域波形。
3. 截取1024个点进行 FFT，绘制单边幅度谱。
4. 截取2048个点进行 FFT，绘制单边幅度谱。
5. 比较两种 FFT：采样率固定时，`Δf=fs/N`，所以2048点 FFT 的频率分辨率是1024点 FFT的2倍（频率间隔减半）。
6. 对2048点频谱执行 IFFT，比较反变换后的波形与原始波形，并计算最大误差。
7. 从2048点幅度谱中排除直流项，找到幅度最大的频率分量。
8. 用该频率和估计幅值构造正弦信号，与原始信号波形比较。
9. 将构造的正弦分量保存成 `results/最大正弦分量.wav`，可直接试听。

## 6. 实验内容第(3)部分：时变音短时频谱详细步骤

1. 读取 `chirp.wav`；若没有，则使用演示 `demo_chirp.wav`。
2. 从头开始把信号依次分成长度为1024点的窗口。
3. 每个窗口乘 Hann 窗后进行 FFT，得到该时间段的幅度谱。
4. 选择前、中、后若干个窗口绘制频谱，观察主频随时间移动。
5. 将所有1024点窗口的频谱按时间排列，形成短时傅里叶时频图。
6. 对 chirp 信号可以看到主频随时间逐渐升高，说明单个“整段FFT”无法描述其频谱在各时刻的变化，而短时频谱可以。

## 7. 主要函数

- `read_mono(path)`：读取 WAV，并按教程要求从多声道中选择一个声道。
- `fft_spectrum(x, fs, n)`：计算指定点数的单边幅度谱。
- `pcm_to_float(x)`：PCM整数数据归一化。
- `select_ding_file()`：优先寻找正式 ding.wav，否则使用演示文件。
- `select_chirp_file()`：优先寻找 chirp.wav，否则使用演示文件。

## 8. 结果与主要结论

- 2048点 FFT 比1024点 FFT具有更细的频率分辨率，能更准确地区分相邻频率成分。
- 对同一段频谱执行 IFFT 能恢复原时域信号，数值误差接近浮点计算精度。
- 最大谱峰对应声音中最主要的正弦成分，但只保留这一分量不能完整还原原声音，因为原信号通常含多个频率分量以及包络变化。
- 对非平稳 chirp 信号，整段傅里叶变换只能给出总体包含哪些频率；1024点短时频谱能够显示主频随时间移动的过程。

## 9. 运行方法

正常运行：

```bash
python main.py
```

如需重新生成演示音频：

```bash
python prepare_demo_audio.py
```

如需尝试录音/播放：

```bash
pip install sounddevice
python audio_io_demo.py
```

## 10. Python版本与依赖

- 已验证：Python 3.13.5
- NumPy 2.3.5
- SciPy 1.17.0
- Matplotlib 3.10.8
- `sounddevice` 仅录音/播放示例需要，主实验不依赖。
