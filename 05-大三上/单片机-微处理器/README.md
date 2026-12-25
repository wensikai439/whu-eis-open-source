<div align="center">

# 单片机-微处理器

微处理器与系统设计（51/STM32 模板与题解）

![Term](https://img.shields.io/badge/Term-Year3-Term1-0F172A?style=flat-square&labelColor=0284C7)
![Type](https://img.shields.io/badge/Credits-2.5-0F172A?style=flat-square&labelColor=0369A1)
![Files](https://img.shields.io/badge/Files-787-0F172A?style=flat-square&labelColor=1D4ED8)

[返回 05-大三上](../README.md) · [返回仓库首页](../../README.md)

</div>

---

**快速跳转**：[`01-课件讲义`](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/)（2） · [`02-历年真题`](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/)（9） · [`03-笔记与习题`](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/)（4） · [`04-实验与代码`](./04-%E5%AE%9E%E9%AA%8C%E4%B8%8E%E4%BB%A3%E7%A0%81/)（772）

## 超大文件直链（> 45 MB · GitHub Releases）

| 文件名 | 大小 | 下载 |
| :--- | :---: | :--- |
| `STM32Cube高效开发教程.PDF` | 74.5 MB | [Release 一键下载](https://github.com/wensikai439/whu-eis-open-source/releases/download/v1.0-large-files/S05_MCU_01_STM32Cube.pdf) |
| `武汉大学单片机原理及应用2005-2015.pdf` | 57.5 MB | [Release 一键下载](https://github.com/wensikai439/whu-eis-open-source/releases/download/v1.0-large-files/S05_MCU_02_2005_2015.pdf) |

## 目录内文件速览

### 01-课件讲义（课件与教材）

- 📄 [微处理器ppt.zip](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/%E5%BE%AE%E5%A4%84%E7%90%86%E5%99%A8ppt.zip)（4.1 MB）
- 📄 [电控培训2__单片机是一个巨大的皇宫.pptx](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/%E7%94%B5%E6%8E%A7%E5%9F%B9%E8%AE%AD2__%E5%8D%95%E7%89%87%E6%9C%BA%E6%98%AF%E4%B8%80%E4%B8%AA%E5%B7%A8%E5%A4%A7%E7%9A%84%E7%9A%87%E5%AE%AB.pptx)（5.5 MB）
### 02-历年真题（期中/期末真题）

- 📄 [-6991a7524d32b4b6.jpg](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/-6991a7524d32b4b6.jpg)（90 KB）
- 📄 [19级-微机原理与系统设计-2021秋-A卷.pdf](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/19%E7%BA%A7-%E5%BE%AE%E6%9C%BA%E5%8E%9F%E7%90%86%E4%B8%8E%E7%B3%BB%E7%BB%9F%E8%AE%BE%E8%AE%A1-2021%E7%A7%8B-A%E5%8D%B7.pdf)（0.5 MB）
- 📄 [1a5c64cc2fa2e62.jpg](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/1a5c64cc2fa2e62.jpg)（0.1 MB）
- 📄 [1f84e246f680b29e.jpg](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/1f84e246f680b29e.jpg)（99 KB）
- 📄 [2022年单片机期末试卷.docx](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/2022%E5%B9%B4%E5%8D%95%E7%89%87%E6%9C%BA%E6%9C%9F%E6%9C%AB%E8%AF%95%E5%8D%B7.docx)（0.3 MB）
- 📄 [2023年单片机期末试卷.docx](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/2023%E5%B9%B4%E5%8D%95%E7%89%87%E6%9C%BA%E6%9C%9F%E6%9C%AB%E8%AF%95%E5%8D%B7.docx)（0.7 MB）
- 📄 [377294fb34b0df68.jpg](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/377294fb34b0df68.jpg)（0.1 MB）
- 📄 [5f4af0c1d2c7a605.jpg](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/5f4af0c1d2c7a605.jpg)（0.1 MB）
- 📄 [单片机2020期末试卷回忆版.docx](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/%E5%8D%95%E7%89%87%E6%9C%BA2020%E6%9C%9F%E6%9C%AB%E8%AF%95%E5%8D%B7%E5%9B%9E%E5%BF%86%E7%89%88.docx)（0.3 MB）
### 03-笔记与习题（复习笔记与题解）

- 📄 [51单片机历年题参考答案.pdf](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/51%E5%8D%95%E7%89%87%E6%9C%BA%E5%8E%86%E5%B9%B4%E9%A2%98%E5%8F%82%E8%80%83%E7%AD%94%E6%A1%88.pdf)（0.5 MB）
- 📄 [8051微处理器_41页汇编语法逐行精讲_重做版.pdf](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/8051%E5%BE%AE%E5%A4%84%E7%90%86%E5%99%A8_41%E9%A1%B5%E6%B1%87%E7%BC%96%E8%AF%AD%E6%B3%95%E9%80%90%E8%A1%8C%E7%B2%BE%E8%AE%B2_%E9%87%8D%E5%81%9A%E7%89%88.pdf)（2.4 MB）
- 📄 [STM32F103C6T6最小系统板.zip](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/STM32F103C6T6%E6%9C%80%E5%B0%8F%E7%B3%BB%E7%BB%9F%E6%9D%BF.zip)（3.1 MB）
- 📄 [武汉大学电子设计竞赛培训安排_01-微处理器系统设计（2026.1.10-28）_2026-01-06.pdf](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E6%AD%A6%E6%B1%89%E5%A4%A7%E5%AD%A6%E7%94%B5%E5%AD%90%E8%AE%BE%E8%AE%A1%E7%AB%9E%E8%B5%9B%E5%9F%B9%E8%AE%AD%E5%AE%89%E6%8E%92_01-%E5%BE%AE%E5%A4%84%E7%90%86%E5%99%A8%E7%B3%BB%E7%BB%9F%E8%AE%BE%E8%AE%A1%EF%BC%882026.1.10-28%EF%BC%89_2026-01-06.pdf)（0.2 MB）
### 04-实验与代码（实验报告与工程代码）

- 📁 [复习手册与代码模板/](./04-%E5%AE%9E%E9%AA%8C%E4%B8%8E%E4%BB%A3%E7%A0%81/%E5%A4%8D%E4%B9%A0%E6%89%8B%E5%86%8C%E4%B8%8E%E4%BB%A3%E7%A0%81%E6%A8%A1%E6%9D%BF/)（770 个文件）
- 📄 [STM32串口示例（读卡器）.zip](./04-%E5%AE%9E%E9%AA%8C%E4%B8%8E%E4%BB%A3%E7%A0%81/STM32%E4%B8%B2%E5%8F%A3%E7%A4%BA%E4%BE%8B%EF%BC%88%E8%AF%BB%E5%8D%A1%E5%99%A8%EF%BC%89.zip)（4.8 MB）
- 📄 [微处理器与系统设计实验-wcl20261026.pptx](./04-%E5%AE%9E%E9%AA%8C%E4%B8%8E%E4%BB%A3%E7%A0%81/%E5%BE%AE%E5%A4%84%E7%90%86%E5%99%A8%E4%B8%8E%E7%B3%BB%E7%BB%9F%E8%AE%BE%E8%AE%A1%E5%AE%9E%E9%AA%8C-wcl20261026.pptx)（5.1 MB）

---
<sub>部分资料整理自历届武大电信院学长学姐与课程群分享；如果能联系到原作者，我们将第一时间补充署名。</sub>
