# 04 Compilers & AI Compilers（精简版：1 教材 + 1 讲义 + 1 项目）

> 对应岗位：编译器线（DSL / IR / CodeGen、MLIR / TileLang / Triton）
>
> 先修：01 计算机系统基础、C++、数据结构；最好学过 02 的 GPU 基础
>
> 本课只保留一条主线，产出一个完整编译器。

---

## 0. 本课配方

| 角色 | 唯一选择 | 语言 | 说明 |
|---|---|---|---|
| 教材 | 《编译原理》第 2 版（“龙书”），Aho 等，机械工业出版社 | 中文 | 只读这一本，按模块跳读 |
| 讲义 | Stanford CS143 编译原理（已下载 01–17 讲到 `downloads/cs143_lectures/`；18 讲源站 404） | 英文 | 与龙书章节一一对应，公开完整 |
| 备用 | 中山大学 张献伟《编译原理》DCS290（在线，不占本地） | 课件英文为主、术语中文标注 | 做 GPU/编译交叉时对照 |
| 项目 | CS143 Cool 编译器 PA1–PA5（作业包按 CS143 官网当季页面下载） | C++ | 一个项目，分 5 个里程碑 |

> 原则：**中文龙书 + CS143 讲义**打底；DCS290 只在线备用。

---

## 1. 这门课解决什么

岗位原话：“参与面向深度学习的 DSL 编译器（如 TileLang 等）的研发，负责设计面向新一代硬件的编译优化，并围绕内部实际的新模型、新算子和性能优化的需求扩展 DSL/IR/CodeGen 的能力。”

编译器工程师要能把“模型的高层语义”一路降到“硬件能执行的指令”，并在每层做优化：

1. **前端**：词法、语法、语义、类型检查、AST。
2. **中端**：IR（三地址码 / SSA）、数据流分析、依赖分析、常量传播、CSE、DCE、内联、循环变换。
3. **后端**：指令选择、寄存器分配、指令调度、代码生成。
4. **AI 特有**：图优化（fusion、layout、量化）、算子调度（tiling、vectorization、tensorization）、自动调优。
5. **现代基础设施**：MLIR 的多层 dialect、Triton 的块级编程、TileLang 的 tile DSL、TVM 的 TensorIR。

### 形象理解

编译器 = **翻译官 + 裁缝**：

- 翻译官：把 DSL 翻成 IR，再翻成机器指令。
- 裁缝：按硬件身材（寄存器数、shared memory 大小、Tensor Core 形状）裁剪循环、切分数据、安排流水线。

**MLIR** 像一套乐高积木：高层 Tensor 方言、中层 Linalg 方言、底层 LLVM 方言，每层都能加自己的积木（dialect）和改装规则（pass）。

**Triton** 像“块级 Python”：你只说“加载 128×128 的块，做 dot，写回”，线程绑定和流水线由编译器安排。

### 数学本质

编译优化常写成“约束下最小化代价”：

\[
\min_{\text{schedule}} \text{Latency}(schedule)\quad \text{s.t.}\ \text{Memory}(schedule)\le M,\ \text{Correctness}
\]

loop tiling：把迭代空间切成 tile：

\[
I=\bigcup_{i,j,k} T_{i,j,k},\quad T_{i,j,k}=[iB_m,(i+1)B_m)\times[jB_n,(j+1)B_n)\times[kB_k,(k+1)B_k)
\]

tile 太小复用不足，太大放不下。编译器/自动调优就是在搜这个平衡点。

**SSA 的本质**：每个变量只定义一次，用 \(\phi\) 函数在控制流汇合处合并，让定义-使用链显式，数据流分析变简单。

---

## 2. 唯一教材

- **《编译原理（第 2 版）》**（龙书），Alfred V. Aho, Monica S. Lam, Ravi Sethi, Jeffrey D. Ullman，机械工业出版社（中文版）。
  - 读法：不要从头读到尾。按模块读第 1–2 章（词法）、第 4 章（语法）、第 5 章（语法制导）、第 6 章（中端/类型）、第 8–9 章（优化/后端）；其余查表。

---

## 3. 唯一讲义：Stanford CS143（已下载）

- 课程主页：https://web.stanford.edu/class/cs143/
- 本地讲义：`downloads/cs143_lectures/`（01–17 讲）
- 备用（在线）：中山大学 DCS290 https://xianweiz.github.io/teach/dcs290/s2022.html
- 特点：CS143 与龙书章节一一对应；DCS290 更偏系统与 GPU 编译视角，需要时在线看。

| 模块 | 讲义内容 | 龙书章节 | 项目里程碑 |
|---|---|---|---|
| M1 词法分析 | 正则、NFA、DFA、最小化 | 第 1–3 章 | PA1 lexer |
| M2 语法分析 I | CFG、LL(1)、递归下降 | 第 4 章 | PA2 parser |
| M3 语法分析 II | LR(0)/SLR/LALR、语法制导翻译 | 第 4–5 章 | PA2 完成 |
| M4 语义分析 | 符号表、类型系统、类型检查 | 第 5–6 章 | PA3 类型检查 |
| M5 运行时环境 | 栈帧、参数传递、GC（了解） | 第 7 章 | — |
| M6 中端 IR 与优化 | 三地址码、CFG、SSA、数据流分析、CSE/DCE/内联 | 第 8–9 章 | PA4 优化 pass |
| M7 后端与代码生成 | 指令选择、寄存器分配、指令调度 | 第 8–9 章 | PA4/PA5 代码生成 |
| M8 AI 编译专题 | MLIR dialect/pass、Triton、TileLang、tiling/autotune | 补充材料 | 选做：Triton kernel 对比 |

**每模块验收**：能画出该阶段的流程图（源码 → AST → IR → 目标码），并解释每一步为什么需要。

---

## 4. 唯一项目：Cool 编译器（PA1–PA5）

用 CS143 的 Cool 语言作业做主线，分 5 个里程碑，最终得到一个能编译 Cool 程序的完整编译器。

- 作业材料：CS143 官网当季 PA 页面（本地未存）
- 语言手册：CS143 官网 Cool manual
- 参考讲义：`downloads/cs143_lectures/`（英文）

**里程碑**

| 里程碑 | 内容 | 验收 |
|---|---|---|
| PA1 | 手写 lexer（正则 → NFA → DFA） | 通过 lexer 测试用例 |
| PA2 | 递归下降 / LR parser，构建 AST | 通过 parser 测试用例 |
| PA3 | 符号表 + 类型检查 | 通过 semant 测试用例 |
| PA4 | 代码生成（MIPS/RISC-V） | 通过代码生成测试 |
| PA5 | 2–3 个优化 pass（常量传播、CSE、DCE） | 优化前后正确性一致 + 报告 |

**验收标准**

- 每个里程碑的官方测试全过（允许参考讲义，但代码自己写）。
- 写一篇 1000 字：**从 `.cl` 源码到可执行文件，你的编译器每一步做了什么**。
- 能解释：SSA 为什么让优化更容易；寄存器分配的图着色怎么工作。
- 加分：用 Triton 写一个 matmul，和手写 CUDA（02 的项目）对比，说明 Triton 编译器帮你做了什么。

**交付**：GitHub 仓库 `cool-compiler`，含 5 个里程碑、测试结果、架构文档。

---

## 5. 反 AI 依赖规则（本课硬性）

1. **语法/语义规则自己推**：FIRST/FOLLOW、LR 项目集、类型规则先在纸上推，再对答案。
2. **编译器代码自己写**：PA1–PA5 不许让 AI 生成；AI 只能 review 你的设计和定位 bug。
3. **30 分钟规则**：测试不过，先自己读测试用例和 AST 打印，满 30 分钟才求助。
4. **每阶段画图**：动手前画出该阶段的输入/输出/数据结构，画不出说明没想清。
5. **AI 只当助教**：可以问“这个概念怎么理解”，不许问“帮我写完这个 pass”。

---

## 6. 自测（能不看资料讲清才算过）

1. 正则怎么转 NFA？子集构造怎么做？
2. LL(1) 和 LR(1) 的区别？FIRST/FOLLOW 怎么算？
3. 什么是 SSA？\(\phi\) 函数解决什么？
4. 到达定义、活跃变量分析各用来做什么？
5. 常量传播、CSE、DCE 的触发条件？
6. 循环分块为什么提升局部性？tile size 怎么选？
7. 寄存器分配的图着色算法大致怎么工作？
8. MLIR 的 Operation / Region / Block / Dialect 是什么关系？
9. `RewritePattern` 和 `ConversionPattern` 的区别？
10. Triton 的 program/block 和 CUDA 的 block/thread 怎么对应？
11. Triton 的 `tl.dot` 怎么映射到 Tensor Core？
12. 算子融合为什么能省带宽？什么时候不能融合？

---

## 7. 与岗位的对应

| 岗位要求 | 本课对应 |
|---|---|
| DSL / IR / CodeGen | M1–M7 |
| MLIR / TileLang / Triton | M8 |
| 编译优化技术 | M6–M7 |
| GPU/NPU 并行执行模型 | M8（结合 02） |
| JIT / 构建 / 多后端 | 项目 + 工程实践 |
| 开源贡献（LLVM/TVM） | M8 后的 issue/PR |

---

## 8. 参考资料（只查不学）

- Stanford CS143：https://web.stanford.edu/class/cs143/
- 中山大学 DCS290：https://xianweiz.github.io/teach/dcs290/s2022.html
- MLIR：https://mlir.llvm.org/
- MLIR Toy Tutorial：https://mlir.llvm.org/docs/Tutorials/Toy/
- Triton Tutorials：https://triton-lang.org/main/getting-started/tutorials/index.html
- TileLang：https://tile-ai.github.io/tilelang/
- TVM：https://tvm.apache.org/docs/
- 汪岩《AI 编译器开发指南》，机械工业出版社，ISBN 9787111716747
