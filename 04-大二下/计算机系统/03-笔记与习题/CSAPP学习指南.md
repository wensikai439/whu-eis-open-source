# 01 Computer Systems（精简版：1 教材 + 1 讲义 + 1 项目）

> 对应岗位：算子 / 通信 / 编译器三条线的共同地基
>
> 先修：C 语言、数据结构
>
> 本课只保留一份主线，不铺开。学完能回答一句话：**程序在真实硬件上为什么快、为什么慢。**

---

## 0. 本课配方

| 角色 | 唯一选择 | 语言 | 说明 |
|---|---|---|---|
| 教材 | 《深入理解计算机系统》第 3 版（龚奕利 / 贺莲 译） | 中文 | 只读这一本，按模块跳读 |
| 讲义 | 西安交通大学 Introduction to Computer Systems 2026（23 份 PDF，已下载到 `downloads/xjtu_ics_slides/`） | 英文课件 | 对应 CSAPP 第 2–9 章，公开完整 |
| 备用 | 南京大学 袁春风《计算机系统基础》MOOC + CMU 15-213 | 中文 / 英文 | 只在卡住时对照，不默认学 |
| 项目 | Cache Lab（缓存模拟器 + 矩阵转置分块优化） | C | 一个项目，打通“缓存 → GEMM tiling” |

> 原则：**一本教材 + 一套讲义 + 一个项目**。其余链接只作查漏，不作为学习任务。

---

## 1. 为什么这门课是第一位

三条线最后都要回答同一个问题：程序在硬件上到底怎么跑。

这门课给你四样东西：

1. **内存层级**：寄存器 → L1/L2/L3 → DRAM → 磁盘。GEMM 的 tiling、shared memory、prefetch，本质都在利用它。
2. **机器级表示**：汇编、调用约定、栈帧。读 PTX/SASS、做 codegen、调 kernel 时必须能看懂“机器在干什么”。
3. **性能优化**：循环展开、减少依赖、提高 ILP、缓存友好。CUDA kernel 优化只是把这套思想搬到 GPU。
4. **虚拟内存 / 链接 / 并发**：算子 workspace、内存池、动态库、JIT、打包都绕不开。

### 形象理解

把 CPU 想成厨师：寄存器是手边的刀和盐，L1/L2 是灶台，L3 是厨房冰箱，DRAM 是楼下超市，磁盘是外地仓库。

**缓存命中** = 伸手就能拿到盐；**缓存未命中** = 菜炒到一半发现没盐，得下楼买。高性能编程的核心之一，就是“把下一步要用的东西提前放到手边”。

### 数学本质

平均访问时间：

\[
AMAT = T_{hit} + MissRate \times MissPenalty
\]

矩阵乘法的分块，本质是把重复访问的数据放进更快的层级，降低 \(MissRate\)，提高有效带宽。02 的 roofline 会把这件事讲得更定量。

---

## 2. 唯一教材

- **《深入理解计算机系统（原书第 3 版）》**，Bryant / O'Hallaron，龚奕利 / 贺莲 译，机械工业出版社，ISBN 9787111544937。
  - 官方学生资源：https://csapp.cs.cmu.edu/3e/students.html
  - 官方 Labs：https://csapp.cs.cmu.edu/3e/labs.html

读法：**不要从头读到尾**。按下面 8 个模块跳读，每章只读与模块目标相关的部分，剩下留作查表。

---

## 3. 唯一讲义：西安交大 ICS 2026（已下载）

- 本地讲义：`downloads/xjtu_ics_slides/`（23 份 PDF，对应 CSAPP 第 2–9 章）
- 课程主页：https://xjtu-ics.github.io/sp-2026/
- 备用（在线，只在卡住时查）：南大袁春风 MOOC
  1. 计算机系统基础（一）https://www.icourse163.org/course/NJU-1001625001
  2. 计算机系统基础（二）https://www.icourse163.org/course/NJU-1001964032
  3. 计算机系统基础（三）https://www.icourse163.org/course/NJU-1002532004

> 公开课件是 PDF 版 slides，不是 .pptx 源文件；内容与 CSAPP 章节一一对应。

| 模块 | 讲义来源 | 教材章节 | 你必须能讲清楚 |
|---|---|---|---|
| M1 系统漫游与数据表示 | 01-overview、02-bits-ints | Ch1–2 | hello 从源码到进程经历了什么；补码、浮点、字节序 |
| M2 机器级表示 I | 03-machine-basics、04-machine-control | Ch3 | 能读 x86-64 汇编、栈帧、调用约定 |
| M3 机器级表示 II 与流水线 | 05-machine-procedures、06-machine-data、10-processor-isa、11–14 processor | Ch3–4 | 数据冒险、分支预测、流水线为什么快 |
| M4 程序性能优化 | 11-optimization-machine-indep、12-optimization-machine-dep | Ch5 | 循环展开、ILP、内存别名、减少依赖 |
| M5 存储层次与缓存 | 08-memory-hierarchy、09-cache-memories | Ch6 | 缓存行、组相联、命中率、局部性 |
| M6 链接与异常控制流 | 13-linking-basic、14-linking-library、17-os-ecf | Ch7–8 | 目标文件、符号、静态/动态库；进程、信号 |
| M7 虚拟内存与系统 I/O | 15-vm-concepts、16-vm-details、15-os-ostep | Ch9–10 | 页表、TLB、mmap、地址翻译；文件描述符、缓冲 |
| M8 网络与并发 | 教材 Ch11–12 + 15-213 备用（XJTU 2026 未覆盖） | Ch11–12 | socket；线程、锁、条件变量、竞争 |

**每模块验收**：合上书，用 300 字自己的话写清楚“这一层解决什么问题、瓶颈在哪、和 GPU 的什么概念对应”。

---

## 4. 唯一项目：Cache Lab

目标：写一个缓存模拟器，再用 blocking 优化矩阵转置。

- 实验材料：CSAPP 官方 Labs 页 https://csapp.cs.cmu.edu/3e/labs.html（本地未存）
- 讲义：`downloads/xjtu_ics_slides/`（西安交大 ICS 2026，23 份）
- 中文对照：`downloads/whu_csapp_slides/`（武大 CSAPP 课件汇总，24 份）
- 课程大纲：https://www.cs.cmu.edu/~213/syllabus/syllabus.pdf

**任务**

1. **模拟器**：解析 `valgrind` 的 memory trace，模拟组相联缓存（可配置 `s` 组、`E` 路、`b` 块），统计 hit/miss/eviction。
2. **优化**：对给定的矩阵转置，用分块（blocking）把 miss 降到课程阈值以下。

**验收标准**

- 模拟器通过课程提供的全部 trace，输出格式与参考一致。
- 转置在 32×32、64×64、61×67 三种规模下 miss 数达标；报告里给出 block size 扫描曲线。
- 写一篇 800 字分析：**为什么 block 太小复用不足、太大把对方行挤出缓存**，并用 \(AMAT\) 和组相联映射解释。

**可选加练（不强制）**：Malloc Lab（显式空闲链表 + 分离适配）。它对应显存分配器/内存池，但本课只要求 Cache Lab 一个项目。

**交付**：GitHub 仓库 `csapp-cachelab`，含代码、测试结果、曲线图、分析文。

---

## 5. 反 AI 依赖规则（本课硬性）

1. **第一遍手敲**：讲义里的代码、项目里的每一行，第一遍必须自己敲，不许让 AI 生成。
2. **30 分钟规则**：卡住先自己查教材/文档/`man`，满 30 分钟仍无解才问 AI，并把“我卡在哪、试过什么”写进提问。
3. **AI 只做 review**：AI 用来检查你的理解、指出 bug、解释报错；不替你写实现。
4. **关掉自动补全**：做项目时关闭 Copilot 类补全，否则你会误以为自己会了。
5. **每模块产出**：300 字总结 + 一张自己画的图，不看资料能复述才算过。

---

## 6. 自测（能不看书画出来才算过）

1. `hello.c` 从预处理到进程执行经历了哪些步骤？
2. `struct` 的对齐规则？为什么有 padding？
3. x86-64 函数调用时参数、返回地址、栈帧怎么放？
4. 什么是伪共享？怎么避免？
5. 缓存行多大？组相联地址怎么划分 tag/set/offset？
6. 矩阵乘法为什么分块能减少 miss？block size 受什么限制？
7. 虚拟地址到物理地址怎么翻译？TLB 和页表各干什么？
8. `fork` + `execve` 发生了什么？写时复制是什么？
9. 线程和进程的区别？锁、条件变量、信号量各解决什么？
10. 内存屏障为什么必要？

---

## 7. 与岗位的对应

| 岗位要求 | 本课对应 |
|---|---|
| memory model / 硬件体系结构 | M2–M3、M5、M7 |
| 性能优化 / 每个 cycle | M4–M5 |
| C++ 工程 / JIT / 打包 | M6、M7 |
| 并发 / 通信 | M6、M8 |
| 读 PTX/SASS | M2 机器级表示 |
| 算子 workspace / 内存池 | M7 + Malloc Lab（可选） |

---

## 8. 参考资料（只查不学）

- CMU 15-213：https://www.cs.cmu.edu/~213/
- CSAPP 学生资源：https://csapp.cs.cmu.edu/3e/students.html
- Drepper, *What Every Programmer Should Know About Memory*：https://people.freebsd.org/~lstewart/articles/cpumemory.pdf
