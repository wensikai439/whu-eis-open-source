# 02 Parallel Computing & GPU Kernels（精简版：1 教材 + 1 讲义 + 1 项目）

> 对应岗位：算子线（CUDA、GEMM、Attention、CUTLASS、DeepGEMM）
>
> 先修：01 计算机系统基础（内存层级、C/C++、性能分析）
>
> 本课只保留一份主线，产出一个能放进简历的 GEMM 仓库。

---

## 0. 本课配方

| 角色 | 唯一选择 | 语言 | 说明 |
|---|---|---|---|
| 教材 | 《CUDA 编程：基础与实践》，樊哲勇，清华大学出版社 | 中文 | 只读这一本，从代码到优化都讲清楚 |
| 讲义 | UIUC ECE408 Summer 2025（22 讲合并为 8 个模块，已下载到 `downloads/ece408_slides/`） | 英文 | 公开、完整、与教材互补 |
| 备用 | *Programming Massively Parallel Processors*（PMPP，ECE408 配套教材） | 英文 | 只在需要时查，不默认读 |
| 项目 | GEMM 优化仓库（naive → shared → register tiling → double buffering） | CUDA C++ | 一个项目，含 roofline + Nsight 报告 |

> **诚实说明**：公开且完整的中文 CUDA 视频/讲义非常少（多为零散博客或付费课）。所以这里“中文优先”落实在**教材**上：中文书打底，英文讲义提供完整体系。这是目前最稳的组合，不硬凑一份不完整的中文课。

---

## 1. 这门课解决什么

岗位原话：“使用 CUDA、Ascend C 和 TileLang，设计、实现并长期维护 GEMM、Attention 以及其他算子。”

这门课把你从“会调 `torch.matmul`”带到“能写出接近硬件峰值的 kernel”。四层认知：

1. **执行模型**：grid → block → warp → thread，SIMT，延迟隐藏，occupancy。
2. **内存层级**：global / shared / register / constant，合并访问，bank conflict。
3. **并行模式**：map、reduce、scan、stencil、矩阵乘法。
4. **性能模型**：roofline、算术强度、带宽/延迟、Tensor Core、profiling。

### 形象理解

GPU 是一个大工厂：

- **SM** = 车间；**warp（32 线程）** = 32 个必须同时做同一动作的工人；
- **shared memory** = 车间里的白板；**global memory** = 远处仓库；
- **tiling** = 把原料分批搬到白板前，别让工人每次都跑仓库；
- **Tensor Core** = 专用矩阵压铸机，一次压一大块。

GPU 优化，本质是：**让工人少跑仓库、多干活、别互相等。**

### 数学本质

对于 \(C = AB\)，\(A\in\mathbb{R}^{M\times K}\)，\(B\in\mathbb{R}^{K\times N}\)：

\[
\text{FLOPs} = 2MNK,\qquad \text{Bytes} \approx 4(MK+KN+MN)
\]

算术强度：

\[
I = \frac{2MNK}{4(MK+KN+MN)}
\]

Roofline：

\[
P \le \min\left(P_{peak},\ I \times B_{mem}\right)
\]

低于脊点时 kernel 是 **memory-bound**；高于脊点才可能 **compute-bound**。tiling 就是在提高有效 \(I\)：把复用放在 shared memory/register 里，减少 HBM 流量。

Attention（单头、序列 \(N\)、维度 \(d\)）：\(\text{FLOPs}\approx 4N^2d\)。朴素实现把 \(N\times N\) 矩阵写回 HBM，流量 \(O(N^2)\)；FlashAttention 用分块 + online softmax 把矩阵留在片上，省的是 HBM 带宽而不是 FLOPs。

---

## 2. 唯一教材

- **《CUDA 编程：基础与实践》**，樊哲勇，清华大学出版社，2020，ISBN 9787302564607。
  - 特点：中文里少见的“从代码到优化”都讲透的书；例子含分子动力学，适合动手。
  - 读法：第 1–3 章打基础，第 4–6 章配合 ECE408 的 tiling/reduction，第 7 章后按需。

---

## 3. 唯一讲义：UIUC ECE408（合并为 8 个模块）

- 课程主页：https://lumetta.web.engr.illinois.edu/408-Sum25/
- 已下载讲义：`downloads/ece408_slides/`（22 讲 PDF + timeline）；历年样卷在 `downloads/ece408_exams/`（8 份）
- 官方文档：CUDA C++ Programming Guide https://docs.nvidia.com/cuda/cuda-c-programming-guide/ ；Best Practices https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/

| 模块 | ECE408 讲次 | 主题 | 教材对应 | 验收 |
|---|---|---|---|---|
| M1 执行模型 | Lecture 1–3 | GPU 架构、grid/block/thread、SIMT | 第 1–2 章 | 能画出一个 kernel 的线程映射 |
| M2 内存与合并访问 | Lecture 4、7 | global/shared/constant、DRAM、coalescing、bank conflict | 第 3 章 | 能解释一次未合并访问为什么慢几倍 |
| M3 并行模式 | Lecture 11–13（14–15 稀疏选读） | reduce、scan、histogram | 第 4–5 章 | 手写 reduction 并做 tree 优化 |
| M4 tiling 与矩阵乘法 | Lecture 5–6 | shared memory tiling、register tiling | 第 6 章 | 写出 3 个版本并对比 |
| M5 卷积 | Lecture 8–10 | convolution、constant memory、tiled conv | 第 6 章 | 能讲清 tiling 的复用来源 |
| M6 数据搬运与性能分析 | Lecture 19–20 | GPU 在 PC 架构中的位置、host/device 传输（profiling 用 Nsight Compute） | 第 7 章 | 用 ncu 定位一个瓶颈 |
| M7 深度学习算子 | Lecture 16–18、21 | 前向/反向、CNN、tensor 运算 | 第 6–7 章 | 能解释 `tl.dot`/mma 的硬件单位 |
| M8 替代方案与前沿 | Lecture 22 | CUDA 之外（OpenCL/SYCL/Triton 等），衔接 05 | 按需 | 能说出算子与通信的边界 |

> 讲义已下载到 `downloads/ece408_slides/`；缺的讲次可按主页文件名规律补。不要贪多，8 个模块够用。

---

## 4. 唯一项目：GEMM 优化仓库

**目标**：同一个 GEMM，写出 4 个版本，用数据证明每一步优化为什么有效。

**任务**

1. `v0` naive：每线程一个输出元素，直接读 global。
2. `v1` shared memory tiling：块加载到 shared，减少 global 读。
3. `v2` register tiling：每线程算多个输出，提高算术强度。
4. `v3` double buffering：计算与加载重叠（可选，加分）。

**验收标准**

- 四个版本正确性测试全过（与 CPU 参考对比，误差 `1e-5`）。
- 在 \(M=N=K=1024, 2048, 4096\) 下测 GFLOPS，画曲线，和 cuBLAS 对比（达到 cuBLAS 的 60% 以上算合格）。
- 附 roofline 图：标出每个版本的算术强度与实测点。
- 附 `ncu` 截图与 800 字分析：**瓶颈是带宽还是计算？为什么 v2 比 v1 快？**
- 能解释：shared memory 大小如何限制 tile size；occupancy 与寄存器压力的权衡。

**交付**：GitHub 仓库 `cuda-gemm-lab`，含代码、benchmark 脚本、roofline、ncu 报告、分析文。

---

## 5. 反 AI 依赖规则（本课硬性）

1. **kernel 自己写**：v0–v2 的代码必须手写；AI 只能在你跑通后做 review。
2. **先画图再写码**：动手前先画线程映射、数据流、shared memory 布局；画不出来说明没想清。
3. **30 分钟规则**：报错/结果不对，先自己看 `ncu`、查文档，满 30 分钟才求助，并写清“我试过什么”。
4. **禁止复制粘贴跑通**：任何粘贴进来的代码，必须能逐行解释，否则删掉重写。
5. **性能必须自己测**：不接受“AI 说这样更快”，只接受你自己测出来的曲线。

---

## 6. 自测（能不看资料讲清才算过）

1. 一个 block 里的线程如何映射到输出元素？warp 分歧会怎样？
2. 什么是合并访问（coalesced）？什么情况下会退化？
3. shared memory 的 bank conflict 怎么产生？怎么用 padding 解决？
4. 为什么 reduction 要用 tree 而不是线性累加？
5. GEMM 的算术强度怎么算？tile 大小如何影响它？
6. occupancy 由什么决定？为什么 occupancy 不是越高越好？
7. roofline 的脊点是什么？你的 kernel 在脊点哪一侧？
8. 为什么 register tiling 能提高性能？
9. double buffering 重叠了什么？需要什么硬件支持？
10. FlashAttention 省的是 FLOPs 还是 HBM 带宽？为什么？

---

## 7. 与岗位的对应

| 岗位要求 | 本课对应 |
|---|---|
| CUDA 算子 | 全部模块 + 项目 |
| GEMM / Attention | M5、M7 |
| CUTLASS / DeepGEMM | M5 之后阅读源码 |
| Tensor Core / PTX | M7 |
| 性能分析 / profiler | M6 + 项目 |
| 内存层级 / bank conflict | M2 |
| 多 GPU / 通信 | M8（衔接 05） |

---

## 8. 参考资料（只查不学）

- ECE408：https://lumetta.web.engr.illinois.edu/408-Sum25/
- CUDA Samples：https://github.com/NVIDIA/cuda-samples
- PTX ISA：https://docs.nvidia.com/cuda/parallel-thread-execution/
- Nsight Compute：https://developer.nvidia.com/nsight-compute
- CUTLASS：https://github.com/NVIDIA/cutlass
- DeepGEMM：https://github.com/deepseek-ai/DeepGEMM
