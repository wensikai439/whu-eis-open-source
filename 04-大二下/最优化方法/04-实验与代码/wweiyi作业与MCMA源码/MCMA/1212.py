import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from scipy.signal import hilbert
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体显示中文
matplotlib.rcParams['axes.unicode_minus'] = False    # 正确显示负号
def generate_waveform(params):
    duration = float(params['duration'].get())
    sample_count = int(params['sample_count'].get())
    fundamental_freq = float(params['fund_freq'].get())
    fundamental_amp = float(params['fund_amp'].get())
    harm_freqs = [float(f) for f in params['harm_freqs'].get().split(',') if f.strip()]
    harm_amps = [float(a) for a in params['harm_amps'].get().split(',') if a.strip()]
    mod_type = params['mod_type'].get()
    mod_freq = float(params['mod_freq'].get())
    mod_index = float(params['mod_index'].get())
    extra_freq = params['extra_freq'].get()
    extra_freq = float(extra_freq) if extra_freq.strip() else None

    t = np.linspace(0, duration, sample_count, endpoint=False)
    wave = fundamental_amp * np.sin(2 * np.pi * fundamental_freq * t)

    for hf, ha in zip(harm_freqs, harm_amps):
        wave += ha * np.sin(2 * np.pi * hf * t)

    if mod_type == 'AM':
        mod_signal = 1 + mod_index * np.sin(2 * np.pi * mod_freq * t)
        wave *= mod_signal
    elif mod_type == 'FM':
        wave = fundamental_amp * np.sin(2 * np.pi * fundamental_freq * t + mod_index * np.sin(2 * np.pi * mod_freq * t))
        for hf, ha in zip(harm_freqs, harm_amps):
            wave += ha * np.sin(2 * np.pi * hf * t)
    elif mod_type == 'FSK' and extra_freq is not None:
        bit_signal = np.sign(np.sin(2 * np.pi * mod_freq * t))
        freq = (fundamental_freq + extra_freq) / 2 + (extra_freq - fundamental_freq) / 2 * bit_signal
        wave = fundamental_amp * np.sin(2 * np.pi * freq * t)
    elif mod_type == 'PSK':
        bit_signal = np.sign(np.sin(2 * np.pi * mod_freq * t))
        wave = fundamental_amp * np.sin(2 * np.pi * fundamental_freq * t + bit_signal * np.pi * mod_index)

    return t, wave

def show_waveform(t, wave):
    window = tk.Toplevel()
    window.title("波形显示")

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(t, wave)
    ax.set_xlabel('时间 [秒]')
    ax.set_ylabel('幅度')
    ax.set_title('生成的波形')
    ax.grid(True)

    canvas = FigureCanvasTkAgg(fig, master=window)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

def save_waveform(wave):
    file_path = filedialog.asksaveasfilename(defaultextension=".txt",
                                             filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
    if file_path:
        np.savetxt(file_path, wave, fmt='%.6f')
        messagebox.showinfo("保存成功", f"波形数据已保存到:\n{file_path}")

def on_generate():
    try:
        t, wave = generate_waveform(entries)
        show_waveform(t, wave)
        entries['wave_data'] = wave
    except Exception as e:
        messagebox.showerror("错误", str(e))

def on_save():
    if 'wave_data' in entries:
        save_waveform(entries['wave_data'])
    else:
        messagebox.showwarning("没有数据", "请先生成波形！")

def on_load_and_analyze():
    try:
        filepath = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
        if not filepath:
            return
        data = np.loadtxt(filepath)

        # 询问解调方式
        mod_type = simpledialog.askstring("选择解调方式", "请输入解调方式（AM、FM、FSK、PSK）：").upper()

        # 解调处理
        if mod_type == 'AM':
            analytic_signal = hilbert(data)
            demodulated = np.abs(analytic_signal)
        elif mod_type == 'FM':
            analytic_signal = hilbert(data)
            phase = np.unwrap(np.angle(analytic_signal))
            demodulated = np.diff(phase)
            demodulated = np.concatenate(([demodulated[0]], demodulated))
        elif mod_type == 'FSK':
            demodulated = np.abs(np.diff(data))
            demodulated = np.concatenate(([0], demodulated))
        elif mod_type == 'PSK':
            analytic_signal = hilbert(data)
            phase = np.unwrap(np.angle(analytic_signal))
            demodulated = np.sign(np.diff(phase))
            demodulated = np.concatenate(([0], demodulated))
        else:
            messagebox.showerror("错误", "不支持的解调方式！")
            return

        # 绘图显示
        window = tk.Toplevel()
        window.title("解调与分析结果")

        fig, axs = plt.subplots(3, 1, figsize=(8, 10))

        axs[0].plot(data)
        axs[0].set_title('原始波形')
        axs[0].grid(True)

        axs[1].plot(demodulated)
        axs[1].set_title(f'{mod_type} 解调后波形')
        axs[1].grid(True)

        fft_mag = np.abs(np.fft.fft(data))
        freqs = np.fft.fftfreq(len(data), d=1/len(data))
        axs[2].plot(freqs[:len(freqs)//2], fft_mag[:len(freqs)//2])
        axs[2].set_title('原始波形频谱 (FFT)')
        axs[2].grid(True)

        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # === 时域统计 + 主频率 ===
        mean_val = np.mean(data)
        std_val = np.std(data)
        max_val = np.max(data)
        min_val = np.min(data)

        fft_half = fft_mag[:len(freqs)//2]
        freqs_half = freqs[:len(freqs)//2]
        fft_half[0] = 0  # 忽略直流分量
        main_freq = freqs_half[np.argmax(fft_half)]

        messagebox.showinfo("分析结果",
            f"主频率: {main_freq:.2f} Hz\n"
            f"均值: {mean_val:.6f}\n"
            f"标准差: {std_val:.6f}\n"
            f"最大值: {max_val:.6f}\n"
            f"最小值: {min_val:.6f}")

    except Exception as e:
        messagebox.showerror("错误", str(e))

def show_help():
    help_text = """
【任意波形发生器 使用说明】

1. 持续时间 (Duration, s)
   - 填写波形生成的总时间，例如1.0秒。

2. 采样点数 (Samples)
   - 填写采样点数，例如1000点。

3. 基波频率 (Fundamental Frequency, Hz)
   - 填写主频率，例如5.0 Hz。

4. 基波幅度 (Fundamental Amplitude)
   - 填写基波振幅，例如1.0。

5. 谐波频率 (Harmonic Frequencies)
   - 用逗号分隔多个谐波频率，例如"15,25"。

6. 谐波幅度 (Harmonic Amplitudes)
   - 用逗号分隔多个谐波幅度，例如"0.5,0.2"。

7. 调制方式 (Modulation)
   - 选择 None / AM / FM / FSK / PSK。

8. 调制频率 (Modulation Frequency)
   - 调制信号频率，比如1Hz。

9. 调制指数 (Modulation Index)
   - 调制深度，例如0.5。

10. FSK第二频率 (Extra Frequency for FSK)
    - 填写FSK时要切换到的另一频率，否则留空。
"""
    help_window = tk.Toplevel()
    help_window.title("使用说明书")
    help_window.geometry("550x600")
    text_box = tk.Text(help_window, wrap='word', font=('Arial', 11))
    text_box.insert('1.0', help_text)
    text_box.config(state='disabled')
    text_box.pack(expand=True, fill='both')

# === 主界面
root = tk.Tk()
root.title("任意波形发生器")

labels = [
    ("duration", "持续时间 (s)"),
    ("sample_count", "采样点数"),
    ("fund_freq", "基波频率 (Hz)"),
    ("fund_amp", "基波幅度"),
    ("harm_freqs", "谐波频率 (逗号分隔)"),
    ("harm_amps", "谐波幅度 (逗号分隔)"),
    ("mod_type", "调制方式 (下拉选择)"),
    ("mod_freq", "调制频率 (Hz)"),
    ("mod_index", "调制指数 (0~1)"),
    ("extra_freq", "FSK第二频率 (Hz，可空)")
]

entries = {}

for i, (key, text) in enumerate(labels):
    tk.Label(root, text=text).grid(row=i, column=0, sticky='e', padx=5, pady=2)
    if key == 'mod_type':
        var = tk.StringVar(root)
        var.set("None")
        option = tk.OptionMenu(root, var, "None", "AM", "FM", "FSK", "PSK")
        option.grid(row=i, column=1, sticky='w', pady=2)
        entries[key] = var
    else:
        entry = tk.Entry(root, width=30)
        entry.grid(row=i, column=1, pady=2)
        entries[key] = entry

entries['duration'].insert(0, "1.0")
entries['sample_count'].insert(0, "1000")
entries['fund_freq'].insert(0, "5.0")
entries['fund_amp'].insert(0, "1.0")
entries['harm_freqs'].insert(0, "")
entries['harm_amps'].insert(0, "")
entries['mod_freq'].insert(0, "1.0")
entries['mod_index'].insert(0, "0.5")
entries['extra_freq'].insert(0, "")

tk.Button(root, text="生成波形", command=on_generate).grid(row=len(labels), column=0, pady=10)
tk.Button(root, text="保存波形", command=on_save).grid(row=len(labels), column=1, pady=10)
tk.Button(root, text="使用说明书", command=show_help).grid(row=len(labels)+1, column=0, pady=10)
tk.Button(root, text="读入波形并解调分析", command=on_load_and_analyze).grid(row=len(labels)+1, column=1, pady=10)

root.mainloop()
