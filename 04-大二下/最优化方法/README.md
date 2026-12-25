<div align="center">

# 最优化方法

凸优化、梯度与无约束优化

![Term](https://img.shields.io/badge/Term-Year2-Term2-0F172A?style=flat-square&labelColor=0284C7)
![Type](https://img.shields.io/badge/Credits-2.0-0F172A?style=flat-square&labelColor=0369A1)
![Files](https://img.shields.io/badge/Files-41-0F172A?style=flat-square&labelColor=1D4ED8)

[返回 04-大二下](../README.md) · [返回仓库首页](../../README.md)

</div>

---

**快速跳转**：[`01-课件讲义`](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/)（1） · [`02-历年真题`](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/)（7） · [`03-笔记与习题`](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/)（18） · [`04-实验与代码`](./04-%E5%AE%9E%E9%AA%8C%E4%B8%8E%E4%BB%A3%E7%A0%81/)（15）

## 目录内文件速览

### 01-课件讲义（课件与教材）

- 📄 [最优化方法_PPT例题详解_v2.docx](./01-%E8%AF%BE%E4%BB%B6%E8%AE%B2%E4%B9%89/%E6%9C%80%E4%BC%98%E5%8C%96%E6%96%B9%E6%B3%95_PPT%E4%BE%8B%E9%A2%98%E8%AF%A6%E8%A7%A3_v2.docx)（17 KB）
### 02-历年真题（期中/期末真题）

- 📄 [2022年最优化方法期末试卷.docx](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/2022%E5%B9%B4%E6%9C%80%E4%BC%98%E5%8C%96%E6%96%B9%E6%B3%95%E6%9C%9F%E6%9C%AB%E8%AF%95%E5%8D%B7.docx)（0.2 MB）
- 📄 [2023年最优化方法期末试卷.docx](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/2023%E5%B9%B4%E6%9C%80%E4%BC%98%E5%8C%96%E6%96%B9%E6%B3%95%E6%9C%9F%E6%9C%AB%E8%AF%95%E5%8D%B7.docx)（1.0 MB）
- 📄 [2024年最优化方法期末试卷.doc](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/2024%E5%B9%B4%E6%9C%80%E4%BC%98%E5%8C%96%E6%96%B9%E6%B3%95%E6%9C%9F%E6%9C%AB%E8%AF%95%E5%8D%B7.doc)（0.3 MB）
- 📄 [2025年最优化方法期末试卷.docx](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/2025%E5%B9%B4%E6%9C%80%E4%BC%98%E5%8C%96%E6%96%B9%E6%B3%95%E6%9C%9F%E6%9C%AB%E8%AF%95%E5%8D%B7.docx)（1.3 MB）
- 📄 [最优化方法_期中复习详解_v2.docx](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/%E6%9C%80%E4%BC%98%E5%8C%96%E6%96%B9%E6%B3%95_%E6%9C%9F%E4%B8%AD%E5%A4%8D%E4%B9%A0%E8%AF%A6%E8%A7%A3_v2.docx)（22 KB）
- 📄 [最优化方法_期末复习手册.docx](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/%E6%9C%80%E4%BC%98%E5%8C%96%E6%96%B9%E6%B3%95_%E6%9C%9F%E6%9C%AB%E5%A4%8D%E4%B9%A0%E6%89%8B%E5%86%8C.docx)（22 KB）
- 📄 [最优化方法试卷详解_公式美化版.docx](./02-%E5%8E%86%E5%B9%B4%E7%9C%9F%E9%A2%98/%E6%9C%80%E4%BC%98%E5%8C%96%E6%96%B9%E6%B3%95%E8%AF%95%E5%8D%B7%E8%AF%A6%E8%A7%A3_%E5%85%AC%E5%BC%8F%E7%BE%8E%E5%8C%96%E7%89%88.docx)（50 KB）
### 03-笔记与习题（复习笔记与题解）

- 📄 [2024302141112_文思凯_01.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/2024302141112_%E6%96%87%E6%80%9D%E5%87%AF_01.docx)（0.9 MB）
- 📄 [2024302141112_文思凯_02.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/2024302141112_%E6%96%87%E6%80%9D%E5%87%AF_02.docx)（0.2 MB）
- 📄 [2024302141112_文思凯_03.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/2024302141112_%E6%96%87%E6%80%9D%E5%87%AF_03.docx)（0.2 MB）
- 📄 [2024302141112_文思凯_04.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/2024302141112_%E6%96%87%E6%80%9D%E5%87%AF_04.docx)（0.3 MB）
- 📄 [2024302141112_文思凯_05.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/2024302141112_%E6%96%87%E6%80%9D%E5%87%AF_05.docx)（0.4 MB）
- 📄 [数值最优化方法.pdf](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E6%95%B0%E5%80%BC%E6%9C%80%E4%BC%98%E5%8C%96%E6%96%B9%E6%B3%95.pdf)（39.3 MB）
- 📄 [最优化方法3-无约束优化3共轭梯度.pdf](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E6%9C%80%E4%BC%98%E5%8C%96%E6%96%B9%E6%B3%953-%E6%97%A0%E7%BA%A6%E6%9D%9F%E4%BC%98%E5%8C%963%E5%85%B1%E8%BD%AD%E6%A2%AF%E5%BA%A6.pdf)（0.4 MB）
- 📄 [第1次课后练习.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E7%AC%AC1%E6%AC%A1%E8%AF%BE%E5%90%8E%E7%BB%83%E4%B9%A0.docx)（18 KB）
- 📄 [第2次课后练习.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E7%AC%AC2%E6%AC%A1%E8%AF%BE%E5%90%8E%E7%BB%83%E4%B9%A0.docx)（19 KB）
- 📄 [第3次课后练习.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E7%AC%AC3%E6%AC%A1%E8%AF%BE%E5%90%8E%E7%BB%83%E4%B9%A0.docx)（0.2 MB）
- 📄 [第4次课后练习.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E7%AC%AC4%E6%AC%A1%E8%AF%BE%E5%90%8E%E7%BB%83%E4%B9%A0.docx)（0.2 MB）
- 📄 [第5次课后练习.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E7%AC%AC5%E6%AC%A1%E8%AF%BE%E5%90%8E%E7%BB%83%E4%B9%A0.docx)（0.2 MB）
- 📄 [第6次课后练习.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E7%AC%AC6%E6%AC%A1%E8%AF%BE%E5%90%8E%E7%BB%83%E4%B9%A0.docx)（0.1 MB）
- 📄 [第一次作业.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E7%AC%AC%E4%B8%80%E6%AC%A1%E4%BD%9C%E4%B8%9A.docx)（0.6 MB）
- 📄 [第三次.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E7%AC%AC%E4%B8%89%E6%AC%A1.docx)（0.5 MB）
- 📄 [第五次.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E7%AC%AC%E4%BA%94%E6%AC%A1.docx)（0.6 MB）
- 📄 [第六次.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E7%AC%AC%E5%85%AD%E6%AC%A1.docx)（0.3 MB）
- 📄 [第四次.docx](./03-%E7%AC%94%E8%AE%B0%E4%B8%8E%E4%B9%A0%E9%A2%98/%E7%AC%AC%E5%9B%9B%E6%AC%A1.docx)（0.9 MB）
### 04-实验与代码（实验报告与工程代码）

- 📁 [最优化方法work2/](./04-%E5%AE%9E%E9%AA%8C%E4%B8%8E%E4%BB%A3%E7%A0%81/%E6%9C%80%E4%BC%98%E5%8C%96%E6%96%B9%E6%B3%95work2/)（15 个文件）

---
<sub>部分资料整理自历届武大电信院学长学姐与课程群分享；如果能联系到原作者，我们将第一时间补充署名。</sub>
