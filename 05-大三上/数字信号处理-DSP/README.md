<div align="center">

# 数字信号处理-DSP

离散信号、FFT、IIR/FIR 滤波器（含 2026 全套课件）

![Term](https://img.shields.io/badge/Term-Year3--Term1-0F172A?style=flat-square&labelColor=0284C7)
![Type](https://img.shields.io/badge/Credits-3.0-0F172A?style=flat-square&labelColor=0369A1)
![Files](https://img.shields.io/badge/Files-67-0F172A?style=flat-square&labelColor=1D4ED8)

[返回 05-大三上](../README.md) · [返回仓库首页](../../README.md)

</div>

---

**快速跳转**：[`01-课件讲义`](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/)（13） · [`02-历年真题`](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/)（30） · [`03-笔记与习题`](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/)（23） · [`04-实验与代码`](./04-%E5%AE%9E%E9%AA%8C%E4%B8%8E%E4%BB%A3%E7%A0%81/)（1）

## 超大文件直链（> 45 MB · GitHub Releases）

| 文件名 | 大小 | 下载 |
| :--- | :---: | :--- |
| `Chapter 10 part1.pdf` | 183.5 MB | [Release 一键下载](https://github.com/wensikai439/whu-eis-open-source/releases/download/v1.0-large-files/S05_DSP_01_Chapter_10_part1.pdf) |
| `Chapter 10 part2.pdf` | 196.9 MB | [Release 一键下载](https://github.com/wensikai439/whu-eis-open-source/releases/download/v1.0-large-files/S05_DSP_02_Chapter_10_part2.pdf) |
| `Chapter 11 part2.pdf` | 85.0 MB | [Release 一键下载](https://github.com/wensikai439/whu-eis-open-source/releases/download/v1.0-large-files/S05_DSP_03_Chapter_11_part2.pdf) |
| `Chapter 13.pdf` | 413.4 MB | [Release 一键下载](https://github.com/wensikai439/whu-eis-open-source/releases/download/v1.0-large-files/S05_DSP_04_Chapter_13.pdf) |
| `Chapter 14.pdf` | 290.0 MB | [Release 一键下载](https://github.com/wensikai439/whu-eis-open-source/releases/download/v1.0-large-files/S05_DSP_05_Chapter_14.pdf) |
| `Chapter 8 part1.pdf` | 129.8 MB | [Release 一键下载](https://github.com/wensikai439/whu-eis-open-source/releases/download/v1.0-large-files/S05_DSP_06_Chapter_8_part1.pdf) |
| `Chapter 8 part2.pdf` | 71.6 MB | [Release 一键下载](https://github.com/wensikai439/whu-eis-open-source/releases/download/v1.0-large-files/S05_DSP_07_Chapter_8_part2.pdf) |
| `Chapter 8 part3.pdf` | 94.0 MB | [Release 一键下载](https://github.com/wensikai439/whu-eis-open-source/releases/download/v1.0-large-files/S05_DSP_08_Chapter_8_part3.pdf) |
| `Chapter 9.pdf` | 275.5 MB | [Release 一键下载](https://github.com/wensikai439/whu-eis-open-source/releases/download/v1.0-large-files/S05_DSP_09_Chapter_9.pdf) |

## 目录内文件速览

### 01-课件讲义（课件与教材）

- 📄 [Lecture01_Intro.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture01_Intro.pdf)（13.9 MB）
- 📄 [Lecture02_DTSig.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture02_DTSig.pdf)（16.1 MB）
- 📄 [Lecture03_DTSys.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture03_DTSys.pdf)（3.3 MB）
- 📄 [Lecture04_DTFT.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture04_DTFT.pdf)（4.9 MB）
- 📄 [Lecture05_DFT.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture05_DFT.pdf)（7.4 MB）
- 📄 [Lecture06_FFT.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture06_FFT.pdf)（5.5 MB）
- 📄 [Lecture07_zTrans.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture07_zTrans.pdf)（2.7 MB）
- 📄 [Lecture08A_LTIFreqAnal.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture08A_LTIFreqAnal.pdf)（7.6 MB）
- 📄 [Lecture08B_LTIFreqAnal.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture08B_LTIFreqAnal.pdf)（8.4 MB）
- 📄 [Lecture09_Sampling.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture09_Sampling.pdf)（11.3 MB）
- 📄 [Lecture10_IIR.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture10_IIR.pdf)（4.5 MB）
- 📄 [Lecture11_FIR.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture11_FIR.pdf)（7.2 MB）
- 📄 [Lecture12_Struct.pdf](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/Lecture12_Struct.pdf)（5.1 MB）

### 02-历年真题（期中/期末真题）

- 📁 **[期末试卷/](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/%E6%9C%9F%E6%9C%AB%E8%AF%95%E5%8D%B7/)**（20 项）
- 📁 **[期中试卷/](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/%E6%9C%9F%E4%B8%AD%E8%AF%95%E5%8D%B7/)**（10 项）

### 03-笔记与习题（复习笔记与题解）

- 📁 **[01_总复习与习题课/](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/01_%E6%80%BB%E5%A4%8D%E4%B9%A0%E4%B8%8E%E4%B9%A0%E9%A2%98%E8%AF%BE/)**（6 项）
- 📁 **[02_课后习题答案/](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/02_%E8%AF%BE%E5%90%8E%E4%B9%A0%E9%A2%98%E7%AD%94%E6%A1%88/)**（4 项）
- 📁 **[个人贡献/](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E4%B8%AA%E4%BA%BA%E8%B4%A1%E7%8C%AE/)**（13 项）

### 04-实验与代码（实验报告与代码）

- 📄 [数字信号处理往年真题精解与PPT对照宝典.html](./04-%E5%AE%9E%E9%AA%8C%E4%B8%8E%E4%BB%A3%E7%A0%81/%E6%95%B0%E5%AD%97%E4%BF%A1%E5%8F%B7%E5%A4%84%E7%90%86%E5%BE%80%E5%B9%B4%E7%9C%9F%E9%A2%98%E7%B2%BE%E8%A7%A3%E4%B8%8EPPT%E5%AF%B9%E7%85%A7%E5%AE%9D%E5%85%B8.html)（7.3 MB）
