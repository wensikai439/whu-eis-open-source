# 03 Deep Learning Systems（精简版：1 教材 + 1 讲义 + 1 项目）

> 对应岗位：算子 / 编译器 / 通信三条线服务的“业务对象”
>
> 先修：Python 基础、线代、求导
>
> 从零开始：默认你没系统学过深度学习，先手推线性回归、MLP、反向传播，再进 Transformer 和训练/推理系统。

---

## 0. 本课配方

| 角色 | 唯一选择 | 语言 | 说明 |
|---|---|---|---|
| 教材 | 《动手学深度学习》（D2L），李沐、Aston Zhang 等 | 中文 | 在线 https://zh.d2l.ai/；离线镜像 `downloads/d2l_html/index.html`（整站 HTML + 本地字体/MathJax，断网也能正常排版） |
| 讲义 | 李沐 D2L 视频 + D2L slide 版 + 上海交大《动手学大模型》 | 中文 | 视频在 B 站；slides 在 `downloads/d2l_html/slides/`；大模型文档在 `downloads/dive-into-llms/` |
| 系统补充 | 《机器学习系统：设计与实现》openmlsys 第 4/5/7 章（选读） | 中文 | 只读系统章节，不整本学 |
| 备用 | CMU 10-414/714 Deep Learning Systems | 英文 | 想深入 autograd/框架时对照 |
| 项目 | NumPy MLP → mini autograd → tiny GPT（一条链，算一个项目） | Python | 产出可放进 GitHub |

> 离线阅读：直接双击 `downloads/d2l_html/index.html`；公式、字体、侧边栏均已本地化。

> 原则：**一本教材 + 一套视频**打底，openmlsys 只作“系统视角”的补充阅读，不另开一门课。

---

## 1. 这门课解决什么

岗位做的是算子、编译器、通信，但它们都在服务模型。你不需要成为调参侠，但必须：

1. 知道一个模型的前向/反向在算什么，才能写出对应的 kernel。
2. 知道训练/推理的显存和通信花在哪，才能理解 05 的并行策略。
3. 知道图、算子、kernel 的分层，才能理解 04 的编译器在降什么。

### 形象理解

- **计算图** = 菜谱：切菜、下锅、装盘，每一步都记下来。
- **自动微分** = 倒着看菜谱：想知道盐放多了影响多少味道，就沿步骤反向追责。
- **梯度** = “参数往右挪一点，损失变好还是变坏，变多少”。
- **KV cache** = 把算过的记忆放冰箱，下次不用从头再算。
- **算子融合** = 洗菜 + 切菜 + 下锅合成一个动作，少洗几次锅（少读写 HBM）。

### 数学本质

线性回归：\(\hat{y}=Wx+b,\ L=\frac12\|\hat{y}-y\|^2\)

softmax 回归：\(p_i=\frac{e^{z_i}}{\sum_j e^{z_j}},\ L=-\sum_i y_i\log p_i\)

链式法则（autograd 的全部）：\(\frac{\partial L}{\partial x}=\sum_i\frac{\partial L}{\partial y_i}\frac{\partial y_i}{\partial x}\)

训练显存粗估（字节，\(P\) 为参数量）：

\[
\text{Memory}\approx \underbrace{4P}_{\text{参数}}+\underbrace{4P}_{\text{梯度}}+\underbrace{8P}_{\text{Adam }m,v}+\underbrace{M_{act}}_{\text{激活}}
\]

Transformer 计算量经验值：前向每 token \(\approx 2P\) FLOPs，训练每 token \(\approx 6P\) FLOPs，注意力另加 \(O(N^2d)\)。

---

## 2. 唯一教材

- **《动手学深度学习》**（D2L），李沐等。
  - 在线：https://zh.d2l.ai/ （中文，完整，含可运行 notebook）
  - 读法：每节代码自己敲一遍，**不要只看**。第 2–4 章是地基，第 5–7 章是 CNN/RNN，第 8–11 章是注意力/优化/计算性能。

---

## 3. 唯一讲义：李沐 D2L 视频（合并为 8 个模块）

B 站搜索 `动手学深度学习 李沐`（全集，与教材逐节对应）。

> D2L 全部用在线资料：教材 https://zh.d2l.ai/ ，视频在 B 站，notebook 用网页端 “Jupyter Notebook / Colab” 直接跑，不占本地空间。

| 模块 | 对应教材 | 主题 | 验收 |
|---|---|---|---|
| M1 预备与线代 | 第 2–3 章 | 张量、广播、矩阵运算、求导 | 用 NumPy 手写线性回归，loss 下降 |
| M2 线性神经网络 | 第 3 章 | 线性回归、softmax 回归、交叉熵 | 手推 \(\partial L/\partial W\)；iris/MNIST 子集跑通 |
| M3 MLP 与反向传播 | 第 4 章 | 感知机、激活、反向传播、梯度检查 | 手写两层 MLP，梯度检查 \(<10^{-6}\)，MNIST >95% |
| M4 训练技巧 | 第 4、11 章 | 过拟合、正则、dropout、优化器 | 能解释 SGD/Momentum/Adam 的差别 |
| M5 CNN | 第 6–7 章 | 卷积、池化、感受野、参数共享 | 手写一个卷积层的前向 |
| M6 注意力与 Transformer | 第 10 章 | scaled dot-product、multi-head、位置编码 | 手写 attention，和 PyTorch 对数值 |
| M7 计算性能 | 第 12 章 | 编译器和解释器、异步计算、多 GPU | 能解释“为什么框架要算子融合” |
| M8 系统视角（选读） | openmlsys 第 4/5/7 章 | AI 编译器、训练系统、推理系统 | 能画出“模型 → 图 → 算子 → kernel”链路 |

> M8 是**选读**，只读 openmlsys 对应章节，不整本学。它的作用是把你从“会训模型”带到“看懂系统”。

---

## 4. 唯一项目：从 NumPy 到 tiny GPT

一条链，四个里程碑，算一个项目。

**里程碑**

1. **NumPy 线性/softmax 回归**：手推梯度 + 梯度下降，不用框架。
2. **NumPy 两层 MLP**：手写前向/反向，梯度检查通过，MNIST 子集 >95%。
3. **mini autograd**：实现 `Tensor`，支持 `+ * matmul relu softmax` 和 `.backward()`，用你的框架训练 MLP。
4. **tiny GPT**：手写 multi-head attention + Transformer block，在 tiny shakespeare 上训练，能生成文本。

**验收标准**

- 每个里程碑都有可运行代码 + 一段“我理解的梯度推导”。
- 梯度检查相对误差 \(<10^{-6}\)。
- tiny GPT 的 loss 明显下降，能生成连贯片段。
- 写 800 字：**attention 的 \(O(N^2)\) 来自哪一步；如果加 KV cache，省了什么。**
- 能口头解释：训练一个 \(P\) 参数模型，FP32 Adam 大概要多少显存。

**交付**：GitHub 仓库 `dl-from-scratch`，四个里程碑分目录，含 notebook 和推导笔记。

---

## 5. 反 AI 依赖规则（本课硬性）

1. **推导必须手写**：每个梯度先自己在纸上推，再对照教材；不许直接问 AI 要公式。
2. **NumPy 阶段禁用框架**：里程碑 1–3 不许用 PyTorch 自动求导，否则等于没学。
3. **30 分钟规则**：训练不收敛，先自己查学习率/初始化/数据，满 30 分钟才求助。
4. **AI 只做 review**：让 AI 检查你的推导和代码，不让它代写。
5. **能复述才算过**：每个模块结束，合上资料讲 3 分钟，讲不出就回去重看。

---

## 6. 自测（能不看资料讲清才算过）

1. 线性回归的闭式解和梯度下降解分别怎么推？
2. softmax + 交叉熵的梯度为什么是 \(\hat{y}-y\)？
3. 反向模式自动微分为什么比前向模式适合深度学习？
4. `broadcast` 的梯度怎么回传？`sum` 在哪个维度？
5. 为什么 softmax 要减最大值？
6. 为什么需要非线性激活？没有会怎样？
7. attention 的 \(O(N^2)\) 来自哪一步？
8. FlashAttention 为什么能省 HBM 但不改变数学结果？
9. 训练 \(P\) 参数模型，FP32 Adam 大概多少显存？激活怎么估？
10. DDP 每步通信什么？通信量和参数量什么关系？
11. 张量并行 / 流水并行 / 专家并行各切什么？
12. KV cache 存什么？为什么能加速自回归推理？
13. 为什么大模型推理常常是 memory-bound？
14. `torch.compile` 大致做了什么？Inductor 和 Triton 什么关系？

---

## 7. 与岗位的对应

| 岗位要求 | 本课对应 |
|---|---|
| GEMM/Attention 算子 | M6、项目里程碑 4 |
| 训练/推理负载分析 | M4、M7、M8 |
| 模型结构与硬件 co-design | M5–M8 |
| 编译器 / DSL | M8（衔接 04） |
| 通信（EP/CP/DP/PP） | M7–M8（衔接 05） |
| 显存 / 内存管理 | M4、M8 |

---

## 8. 参考资料（只查不学）

- D2L：https://zh.d2l.ai/
- openmlsys：https://openmlsys.github.io/cn/
- CMU 10-414/714：https://dlsyscourse.org/
- MLC（陈天奇）：https://mlc.ai/summer22-zh/
- FlashAttention：https://arxiv.org/abs/2205.14135
- Megatron-LM：https://arxiv.org/abs/1909.08053
