# 05 HPC & Collective Communication（精简版：1 教材 + 1 讲义 + 1 项目）

> 对应岗位：通信线（NCCL/HCCL、DeepEP、RDMA/RoCE/IB）
>
> 先修：01 计算机系统基础、02 GPU 基础；最好有 Linux + C/C++ 经验
>
> 本课只保留一条主线，产出一份能讲清“带宽从哪来、瓶颈在哪”的通信报告。

---

## 0. 本课配方

| 角色 | 唯一选择 | 语言 | 说明 |
|---|---|---|---|
| 教材 | 《计算机体系结构：量化研究方法》第 6 版，Hennessy / Patterson | 中文 | 只读第 2/4/5/6 章 + 互联网络附录 |
| 讲义 | CMU 15-418/618 Parallel Computer Architecture（合并为 8 个模块，24 份已全部下载到 `downloads/15-418_slides/`；13/14 讲源站无/失效） | 英文 | 公开完整，先修就是 CSAPP |
| 专题材料 | NCCL 官方文档 + NCCL Tests + DeepEP README | 英文 | 不是完整课，是通信专题阅读 |
| 备用 | MIT 6.172 Performance Engineering of Software Systems | 英文 | 想练“每个 cycle”的性能工程时用 |
| 项目 | MPI 手写 ring all-reduce + NCCL 2/4 卡 benchmark 报告 | C/C++ | 一个项目，两个阶段 |

> 原则：**一本体系结构书 + 一套并行体系结构讲义**打底，NCCL/DeepEP 只作为通信专题材料，不另开课。

---

## 1. 这门课解决什么

岗位原话：“针对不同通信场景和网络架构，设计、实现并长期维护通信算子（如 DeepEP 中的 EP、CP/DP、Engram、PP），同时持续对 NCCL/HCCL 等主流集合通信库进行调优和排障。”

通信工程师要同时懂 **并行体系结构、性能模型、集合通信算法、网络硬件**：

1. **并行体系结构**：多核、SIMD、GPU、NUMA、缓存一致性、互联网络。
2. **性能模型**：Amdahl、强/弱扩展、roofline、\(\alpha\)-\(\beta\) 通信模型。
3. **集合通信**：broadcast、reduce、all-reduce、all-gather、reduce-scatter、all-to-all；ring/tree。
4. **网络与 RDMA**：NVLink、PCIe、InfiniBand、RoCE、GPUDirect RDMA、IBGDA。

### 形象理解

- **ring all-reduce** = 接力传球：每人只传给左右邻居，转 \(N-1\) 圈，最后人人有全量，不会堵在中心。
- **tree all-reduce** = 层层汇报：先小组汇总，再部门汇总，最后全员广播。
- **NVLink** = 楼内电梯；**PCIe** = 楼间马路；**InfiniBand** = 城市高速；**RoCE** = 在普通以太网上开高速公交专用道。
- **RDMA** = 快递直达：网卡直接把数据放进对方内存，不经过对方 CPU 前台登记。

### 数学本质

Amdahl 定律（固定规模）：

\[
S(N)=\frac{1}{(1-p)+p/N}
\]

\(\alpha\)-\(\beta\) 通信模型：

\[
T(n)=\alpha+\beta n
\]

\(\alpha\) 是延迟，\(\beta\) 是每字节时间；小消息看 \(\alpha\)，大消息看 \(\beta\)。

ring all-reduce（消息 \(S\)，\(N\) 个 rank）：每 rank 收发

\[
\text{Bytes per rank}=\frac{2(N-1)}{N}S
\]

总线带宽与算法带宽：

\[
\text{busbw}=\text{algbw}\times\frac{2(N-1)}{N}
\]

\(N\) 很大时系数趋近 2，所以看 NCCL 报告时 **busbw 才接近硬件上限**。

---

## 2. 唯一教材

- **《计算机体系结构：量化研究方法（第 6 版）》**，Hennessy / Patterson，人民邮电出版社，ISBN 9787115565693。
  - 读法：第 2 章（存储层次）、第 4 章（数据级并行）、第 5 章（线程级并行）、第 6 章（仓储级并行）、附录（互联网络）。其余查表。

---

## 3. 唯一讲义：CMU 15-418（合并为 8 个模块）

- 课程主页：https://www.cs.cmu.edu/~418/
- 课程大纲：https://www.cs.cmu.edu/~418/syllabus/syllabus.pdf

| 模块 | 15-418 主题 | 教材对应 | 你必须能讲清楚 |
|---|---|---|---|
| M1 并行硬件与模型 | 多核、SIMD、GPU、NUMA | 第 4–5 章 | 并行度从哪来，为什么有上限 |
| M2 缓存一致性与内存模型 | MSI/MESI、顺序/弱一致性 | 第 5 章 | MESI 状态转换；什么时候迁移 cache line |
| M3 互联网络 | 总线、crossbar、fat-tree、ring、mesh | 附录 | 估算 ring 的 bisection bandwidth |
| M4 性能模型 | Amdahl、强/弱扩展、roofline | 第 2 章 | 给定程序判断串行瓶颈 |
| M5 并行编程与性能 | pthreads/OpenMP、同步、false sharing | 第 5 章 | 手写并行程序并 profiling |
| M6 集合通信算法 | broadcast/reduce/all-reduce/all-gather/all-to-all、ring/tree | 补充 | 手推 ring all-reduce 每步收发量 |
| M7 NCCL 专题 | communicator、ring/tree 选择、拓扑、调优、排障 | NCCL 文档 | 看懂 `nvidia-smi topo -m` 与 NCCL 日志 |
| M8 DeepEP / RDMA 专题 | MoE EP、dispatch/combine、RDMA verbs、RoCE/IB | DeepEP README | 画出一次 dispatch/combine 数据流 |

> M7–M8 是**通信专题阅读**，不是完整课程：以 NCCL 官方文档和 DeepEP README 为主，配合 15-418 的体系结构底子理解。

---

## 4. 唯一项目：ring all-reduce + NCCL benchmark

**阶段 A：MPI 手写 ring all-reduce**

- 实现 reduce-scatter + all-gather 两阶段。
- 验收：正确性通过（与 `MPI_Allreduce` 对比）；测不同 \(N\) 和消息大小的带宽/延迟；画 busbw vs size 曲线；和 OpenMPI 内置 all-reduce 对比。

**阶段 B：NCCL 多卡 benchmark 报告**

- 用 NCCL Tests 跑 2/4 卡 all-reduce、all-gather。
- 验收：画 busbw vs message size 曲线；解释小消息看延迟、大消息看带宽；用 `nvidia-smi topo -m` 判断拓扑并解释 NCCL 选路；尝试 `NCCL_ALGO`、`NCCL_PROTO` 调优并记录差异。

**共同验收标准**

- 报告里用 \(\alpha\)-\(\beta\) 模型拟合曲线，给出 \(\alpha\)、\(\beta\) 估计值。
- 能解释为什么 busbw = algbw × 2(N−1)/N。
- 能解释一次 DDP 训练每步通信多少字节。
- 写 1000 字：**通信瓶颈在延迟还是带宽？你的数据支持这个结论吗？**

> 没有多卡硬件时：阶段 A 可在单机多进程做；阶段 B 用学校集群或云 GPU；RDMA 用 SoftRoCE 跑一次 ping-pong。

**交付**：GitHub 仓库 `collective-comm-lab`，含 MPI 代码、benchmark 脚本、曲线、报告。

---

## 5. 反 AI 依赖规则（本课硬性）

1. **算法自己推**：ring all-reduce 的两阶段收发量先在纸上算，再写码。
2. **代码自己写**：MPI 实现不许 AI 生成；AI 只 review 死锁/正确性。
3. **数据自己测**：性能结论必须来自你自己的 benchmark，不接受“理论上应该更快”。
4. **30 分钟规则**：hang/死锁/带宽异常，先自己看日志和拓扑，满 30 分钟才求助。
5. **区分实测与文献**：报告里把“我测到的”和“文献说的”分开写，不许混淆。

---

## 6. 自测（能不看资料讲清才算过）

1. MESI 四个状态是什么？什么时候发生 cache line 迁移？
2. 什么是 false sharing？怎么避免？
3. Amdahl 和 Gustafson 的区别？强/弱扩展怎么测？
4. ring all-reduce 两个阶段各做什么？每 rank 发多少字节？
5. 为什么 busbw = algbw × 2(N−1)/N？
6. tree 和 ring all-reduce 各适合什么场景？
7. \(\alpha\)-\(\beta\) 模型里，小消息和大消息分别受什么限制？
8. NCCL 怎么识别 NVLink/PCIe/IB？拓扑错误会怎样？
9. DeepEP 的 dispatch 和 combine 各做什么？为什么 MoE 需要 all-to-all？
10. RDMA 的 QP/CQ/MR 是什么？send/recv 和 read/write 有什么区别？
11. RoCEv2 和 InfiniBand 的区别？PFC/ECN 解决什么？
12. GPUDirect RDMA 省掉了哪次拷贝？
13. DDP、FSDP、TP、PP、EP 各自通信什么？

---

## 7. 与岗位的对应

| 岗位要求 | 本课对应 |
|---|---|
| DeepEP 的 EP/CP/DP/PP | M8 + 项目阶段 B |
| NCCL/HCCL 调优排障 | M7 |
| RDMA / RoCE / IB | M8 |
| 网络架构 / 拓扑 | M3、M7 |
| 性能分析 / 带宽模型 | M4、M6 + 项目 |
| 大规模互联 | M3、M8 |

---

## 8. 参考资料（只查不学）

- CMU 15-418：https://www.cs.cmu.edu/~418/
- MIT 6.172 OCW：https://ocw.mit.edu/courses/6-172-performance-engineering-of-software-systems-fall-2018/
- NCCL docs：https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/
- NCCL tests：https://github.com/NVIDIA/nccl-tests
- DeepEP：https://github.com/deepseek-ai/DeepEP
- RDMAmojo：https://www.rdmamojo.com/
- NVIDIA GPUDirect RDMA：https://docs.nvidia.com/cuda/gpudirect-rdma/
- Dally & Towles, *Principles and Practices of Interconnection Networks*
