# DSP 重点补充（按考点编号）

> 本文只补四篇笔记未覆盖或未展开的部分，内容以课件原文为主，公式按课件口径整理。补充的是第 2、3、4、6、8、9、10、11、12、15 条；第 1、5、7、13、14、16 条已由原笔记覆盖（第 14 条“谱变换”对应课件“模拟谱变换 / 数字谱变换”，见原笔记 Part4 的频带变换与模数直接变换），不再重复。

---

## 第 2 条补充：线性卷积的列表法

卷积和定义为

$$
y[n]=\sum_{m=-\infty}^{\infty}x[m]h[n-m]=x[n]*h[n]
$$

**列表法**把每一个 $h[k]$ 与整段 $x[n]$ 相乘，再把结果按移位逐行错开相加。

设

$$
x[n]=\{1,\underset{\uparrow}{2},0,1\},\qquad h[n]=\{2,\underset{\uparrow}{2},1,1\}
$$

两序列长度均为 4，卷积结果长度为 $4+4-1=7$，对应 $n=0,1,\cdots,6$。

| $n$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| $h[0]x[n]$ | 2 | 4 | 0 | 2 |  |  |  |
| $h[1]x[n-1]$ |  | 2 | 4 | 0 | 2 |  |  |
| $h[2]x[n-2]$ |  |  | 1 | 2 | 0 | 1 |  |
| $h[3]x[n-3]$ |  |  |  | 1 | 2 | 0 | 1 |
| $y[n]$ | 2 | 6 | 5 | 5 | 4 | 1 | 1 |

所以

$$
y[n]=\{2,\underset{\uparrow}{6},5,5,4,1,1\}
$$

直观上，这就是把 $h[n]$ 的每个系数当作“权重”，分别乘到 $x[n]$ 上，再按延迟错位叠加。它与多项式乘法是同一件事：$x$ 与 $h$ 的系数多项式相乘，系数就是卷积结果。

> 圆周卷积的列表法原笔记 Part3 已有完整表格，此处只补线性卷积。

---

## 第 3 条补充：能量信号与功率信号

### 能量与平均功率

序列 $x[n]\in\mathbb{C}$ 的能量定义为

$$
E_x\triangleq\sum_{n=-\infty}^{\infty}x[n]x^*[n]=\sum_{n=-\infty}^{\infty}\lvert x[n]\rvert^2
$$

平均功率定义为

$$
P_x\triangleq
\begin{cases}
\displaystyle\lim_{K\to\infty}\frac{1}{2K+1}\sum_{n=-K}^{K}\lvert x[n]\rvert^2, & x[n]\text{ 为非周期信号}\\[2mm]
\displaystyle\frac{1}{N}\sum_{n=0}^{N-1}x[n]x^*[n], & x[n]\text{ 为周期信号}
\end{cases}
$$

### 三类信号

- **能量信号**：$E_x<\infty$。此时 $P_x=0$。例如有限长序列、总能量有限的无限长序列。
- **功率信号**：$0<P_x<\infty$。此时 $E_x=\infty$。例如周期序列、具有非零有限平均功率的非周期序列。
- **既非能量信号也非功率信号**：$E_x=\infty$ 且 $P_x=\infty$。

### 有界、绝对可和、平方可和

- 有界序列：存在 $B_x<\infty$，使 $\lvert x[n]\rvert\le B_x,\ \forall n\in\mathbb{Z}$。
- 绝对可和序列：

$$
\sum_{n=-\infty}^{\infty}\lvert x[n]\rvert<\infty
$$

- 平方可和序列：

$$
\sum_{n=-\infty}^{\infty}\lvert x[n]\rvert^2<\infty
$$

### 关系与判断题结论

- 平方可和序列的能量有限，因此**一定是能量信号**。
- 绝对可和一定平方可和，因此**绝对可和信号一定是能量信号**。
- 平方可和**不一定**绝对可和。
- 功率信号**不一定**是周期信号。
- 两个或两个以上周期序列的积仍是周期序列。

> 直观理解：能量信号是“总能量装得下”的信号，功率信号是“总能量装不下、但长期平均功率有限”的信号。周期信号会一直延续，所以能量无限，只能谈论平均功率。

---

## 第 4 条补充：四大变换、变换对、对称性、Sinc 与吉布斯

### 4.1 四种傅里叶变换的分工

| 特性 | CTFT | CTFS | DTFT | DFT/FFT |
|---|---|---|---|---|
| 时域特点 | 连续、非周期 | 连续、周期 | 离散、非周期 | 离散、周期 |
| 频域特点 | 连续、非周期 | 离散、非周期 | 连续、周期 | 离散、周期 |
| 核心操作 | 积分 $\int$ | 求和 $\sum$ | 求和 $\sum$ | 求和 $\sum$ |
| 主要应用 | 理论分析基础 | 周期模拟信号 | 离散信号理论 | 数字处理核心 |

### 4.2 定义与相互关系

CTFT：

$$
X(j\Omega)=\int_{-\infty}^{\infty}x(t)e^{-j\Omega t}\,\mathrm{d}t,
\qquad
x(t)=\frac{1}{2\pi}\int_{-\infty}^{\infty}X(j\Omega)e^{j\Omega t}\,\mathrm{d}\Omega
$$

DTFT：

$$
X(e^{j\omega})=\sum_{n=-\infty}^{\infty}x[n]e^{-j\omega n},
\qquad
x[n]=\frac{1}{2\pi}\int_{2\pi}X(e^{j\omega})e^{j\omega n}\,\mathrm{d}\omega
$$

DFS（周期为 $N$，$W_N=e^{-j2\pi/N}$）：

$$
\tilde{X}[k]=\sum_{n=0}^{N-1}\tilde{x}[n]W_N^{kn},
\qquad
\tilde{x}[n]=\frac{1}{N}\sum_{k=0}^{N-1}\tilde{X}[k]W_N^{-kn}
$$

DFT（有限长 $N$）：

$$
X[k]=\sum_{n=0}^{N-1}x[n]W_N^{kn},
\qquad
x[n]=\frac{1}{N}\sum_{k=0}^{N-1}X[k]W_N^{-kn}
$$

相互关系：

- DFT 是 DTFT 在 $\omega=2\pi k/N$ 处的 $N$ 点等间隔采样：

$$
X[k]=X(e^{j\omega})\Big|_{\omega=2\pi k/N},\qquad k=0,1,\cdots,N-1
$$

- DFS 是 DFT 的周期延拓，DFT 是 DFS 取一个周期。
- 采样后序列的 DTFT 与模拟信号 CTFT 的关系：

$$
X(e^{j\omega})=\frac{1}{T}\sum_{k=-\infty}^{\infty}X_a\!\left(j\frac{\omega-2\pi k}{T}\right),
\qquad \omega=\Omega T
$$

- DTFT 关于 $\omega$ 以 $2\pi$ 为周期；CTFT 一般不是周期函数。

### 4.3 常用变换对

**常用 DTFT 对**（$W_N$ 相关周期延拓略写）：

| 序列 | DTFT |
|---|---|
| $\delta[n]$ | $1$ |
| $1$ | $\displaystyle\sum_{k=-\infty}^{\infty}2\pi\delta(\omega-2\pi k)$ |
| $a^n u[n],\ \lvert a\rvert<1$ | $\displaystyle\frac{1}{1-ae^{-j\omega}}$ |
| $na^n u[n],\ \lvert a\rvert<1$ | $\displaystyle\frac{ae^{-j\omega}}{(1-ae^{-j\omega})^2}$ |
| $u[n]$ | $\displaystyle\frac{1}{1-e^{-j\omega}}+\sum_{k=-\infty}^{\infty}\pi\delta(\omega-2\pi k)$ |
| $\cos(\omega_0 n)$ | $\displaystyle\pi\sum_{k=-\infty}^{\infty}\big[\delta(\omega-\omega_0-2\pi k)+\delta(\omega+\omega_0-2\pi k)\big]$ |
| $\sin(\omega_0 n)$ | $\displaystyle\frac{\pi}{j}\sum_{k=-\infty}^{\infty}\big[\delta(\omega-\omega_0-2\pi k)-\delta(\omega+\omega_0-2\pi k)\big]$ |
| $\displaystyle\frac{\sin(\omega_c n)}{\pi n}$ | $\displaystyle\begin{cases}1, & \lvert\omega\rvert\le\omega_c\\0, & \omega_c<\lvert\omega\rvert\le\pi\end{cases}$（按 $2\pi$ 周期延拓） |

**常用 CTFT 对**：

| 时间信号 | CTFT |
|---|---|
| $\delta(t)$ | $1$ |
| $1$ | $2\pi\delta(\Omega)$ |
| $e^{j\Omega_0 t}$ | $2\pi\delta(\Omega-\Omega_0)$ |
| $\cos(\Omega_0 t)$ | $\pi[\delta(\Omega-\Omega_0)+\delta(\Omega+\Omega_0)]$ |
| $\operatorname{rect}(t/T)$ | $T\operatorname{sinc}\!\left(\dfrac{\Omega T}{2\pi}\right)$ |
| $\operatorname{sinc}(t/T)$ | $T\operatorname{rect}\!\left(\dfrac{\Omega T}{2\pi}\right)$ |

其中 $\operatorname{sinc}(t)=\dfrac{\sin(\pi t)}{\pi t}$。

**常用运算性质**：

| 性质 | CTFT | DTFT |
|---|---|---|
| 线性 | $ax_1(t)+bx_2(t)\leftrightarrow aX_1(j\Omega)+bX_2(j\Omega)$ | $ax_1[n]+bx_2[n]\leftrightarrow aX_1(e^{j\omega})+bX_2(e^{j\omega})$ |
| 时移 | $x(t-t_0)\leftrightarrow e^{-j\Omega t_0}X(j\Omega)$ | $x[n-n_0]\leftrightarrow e^{-j\omega n_0}X(e^{j\omega})$ |
| 频移 | $e^{j\Omega_0t}x(t)\leftrightarrow X\big(j(\Omega-\Omega_0)\big)$ | $e^{j\omega_0n}x[n]\leftrightarrow X(e^{j(\omega-\omega_0)})$ |
| 尺度 | $x(at)\leftrightarrow\dfrac{1}{\lvert a\rvert}X\!\left(j\dfrac{\Omega}{a}\right)$ | — |
| 时域卷积 | $x(t)*y(t)\leftrightarrow X(j\Omega)Y(j\Omega)$ | $x[n]*y[n]\leftrightarrow X(e^{j\omega})Y(e^{j\omega})$ |
| 时域相乘 | $x(t)y(t)\leftrightarrow\dfrac{1}{2\pi}X(j\Omega)*Y(j\Omega)$ | $x[n]y[n]\leftrightarrow\dfrac{1}{2\pi}X(e^{j\omega})\circledast Y(e^{j\omega})$ |
| 帕塞瓦尔 | $\displaystyle\int\lvert x(t)\rvert^2\mathrm{d}t=\frac{1}{2\pi}\int\lvert X(j\Omega)\rvert^2\mathrm{d}\Omega$ | $\displaystyle\sum_n\lvert x[n]\rvert^2=\frac{1}{2\pi}\int_{2\pi}\lvert X(e^{j\omega})\rvert^2\mathrm{d}\omega$ |

### 4.4 对称性

DTFT 的基本对称关系：

$$
x[-n]\longleftrightarrow X(e^{-j\omega}),\qquad
x^*[n]\longleftrightarrow X^*(e^{-j\omega}),\qquad
x^*[-n]\longleftrightarrow X^*(e^{j\omega})
$$

若 $x[n]$ 为实序列：

$$
X(e^{j\omega})=X^*(e^{-j\omega})
$$

- 实偶序列的 DTFT 为纯实函数；
- 实奇序列的 DTFT 为纯虚函数。

DFT 的循环对称（$x[n]$ 为实序列）：

$$
X[k]=X^*[\langle -k\rangle_N]
$$

即 $X[k]$ 的实部循环偶对称，虚部循环奇对称。

CTFT 的共轭对称（$x(t)$ 为实信号）：

$$
X(-j\Omega)=X^*(j\Omega)
$$

### 4.5 Sinc 函数及其变换

$$
\operatorname{sinc}(t)=\frac{\sin(\pi t)}{\pi t}
$$

性质：

- 关于 $t=0$ 对称，$\operatorname{sinc}(0)=1$；
- 零点在 $t=\pm1,\pm2,\cdots$；
- 平方可积，但**不是绝对可积**；
- 无限可微，是平滑函数；
- 傅里叶变换为矩形：

$$
\operatorname{sinc}\!\left(\frac{t}{T}\right)\longleftrightarrow T\operatorname{rect}\!\left(\frac{\Omega T}{2\pi}\right)
$$

理想低通滤波器的单位冲激响应为

$$
h_{\mathrm{LP}}[n]=\frac{\sin(\omega_c n)}{\pi n},
\qquad
H_{\mathrm{LP}}(e^{j\omega})=
\begin{cases}
1, & \lvert\omega\rvert\le\omega_c\\
0, & \omega_c<\lvert\omega\rvert\le\pi
\end{cases}
$$

该 $h_{\mathrm{LP}}[n]$ 不是绝对可和序列，且为双边无限长、非因果，因此理想低通滤波器物理上不可实现。实际滤波器必须允许通带波动、阻带起伏和过渡带。

### 4.6 吉布斯现象

用有限项傅里叶级数逼近具有间断点的理想滤波器频率响应时，在间断点附近会出现振荡和过冲；并且无论增加多少项（即增大滤波器阶数），最大过冲量约为跳变值的 **9%**，不会消失。这就是**吉布斯现象**。

直观理解：截断相当于在频域突然“砍断”，时域必然产生振铃；增加项数只能让振铃变窄，不能让它变矮。抑制吉布斯现象的办法是减小窗函数的最大旁瓣高度（加窗），而不是单纯增大 $N$。

---

## 第 6 条补充：系统特性的 Z 域判据

时域判据：

- 线性：$T(ax_1[n]+bx_2[n])=aT(x_1[n])+bT(x_2[n])$。
- 时不变：$T(x[n-m])=y[n-m]$。
- 因果（LTI）：$h[n]=0,\ \forall n<0$。
- 稳定（LTI，BIBO）：$\displaystyle\sum_{n=-\infty}^{\infty}\lvert h[n]\rvert<\infty$。

设系统函数

$$
H(z)=\frac{Y(z)}{X(z)}=\sum_{n=-\infty}^{\infty}h[n]z^{-n}
$$

则 Z 域判据为：

1. **因果**：$H(z)$ 的收敛域是过最大幅度极点的圆外，即 $\lvert z\rvert>\max_i\lvert p_i\rvert$。
2. **稳定**：$H(z)$ 的收敛域包含单位圆 $\lvert z\rvert=1$。这是充要条件。
3. **因果且稳定**：全部极点都在单位圆内，$\lvert p_i\rvert<1$。
4. **反因果且稳定**：全部极点都在单位圆外，$\lvert p_i\rvert>1$。

例：$H(z)=\dfrac{1}{1-2z^{-1}}$，极点在 $z=2$。

- 若收敛域为 $\lvert z\rvert>2$，系统因果但不稳定；
- 若收敛域为 $\lvert z\rvert<2$，系统反因果，但收敛域包含单位圆，因此稳定，冲激响应为

$$
h[n]=-2^n u[-n-1]
$$

例：$H(z)=\dfrac{(z-1)(z-2)}{(z-0.5)(z+0.8)}$，极点为 $0.5,-0.8$。若系统因果，则收敛域为 $\lvert z\rvert>0.8$，包含单位圆，所以稳定。

> 直观理解：极点像“鼓包”，越靠近单位圆，单位圆上的频率响应在该极点对应频率附近越尖锐；极点跑到单位圆外，因果系统的收敛域就包不住单位圆，系统失稳。

---

## 第 8 条补充：Z 变换与收敛域

### 8.1 定义

$$
X(z)=\sum_{n=-\infty}^{\infty}x[n]z^{-n},\qquad z\in\mathbb{C}
$$

若收敛域包含单位圆，则

$$
X(e^{j\omega})=X(z)\Big|_{z=e^{j\omega}}
$$

即 DTFT 是 Z 变换在单位圆上的取值。

### 8.2 收敛域（ROC）

收敛域是使 $X(z)$ 绝对收敛的 $z$ 的集合：

$$
\sum_{n=-\infty}^{\infty}\lvert x[n]\rvert\lvert z\rvert^{-n}<\infty
$$

四类序列的收敛域：

| 序列类型 | 收敛域 |
|---|---|
| 有限长序列 | $0<\lvert z\rvert<\infty$（根据是否含 $n<0$ 或 $n>0$，可能包含或排除 $z=0,\infty$） |
| 右边序列 | $\lvert z\rvert>r$ |
| 左边序列 | $\lvert z\rvert<r$ |
| 双边序列 | $r_2<\lvert z\rvert<r_1$ |

基本性质：

- 收敛域内不能含有极点；
- 收敛域以极点为边界；
- 若 $x[n]$ 绝对可和，则收敛域包含单位圆；
- 右边序列的收敛域向外，左边序列的收敛域向内。

例：

$$
a^n u[n]\longleftrightarrow\frac{1}{1-az^{-1}},\qquad \lvert z\rvert>\lvert a\rvert
$$

$$
-a^n u[-n-1]\longleftrightarrow\frac{1}{1-az^{-1}},\qquad \lvert z\rvert<\lvert a\rvert
$$

两式的代数表达式相同，但收敛域不同，对应的序列也不同。**因此写 Z 变换必须写收敛域。**

### 8.3 有理 Z 变换、零点与极点

$$
X(z)=\frac{B(z)}{A(z)}
=\frac{b_0+b_1z^{-1}+\cdots+b_Mz^{-M}}{1+a_1z^{-1}+\cdots+a_Nz^{-N}}
$$

- 分子为零的 $z$ 是**零点**；
- 分母为零的 $z$ 是**极点**；
- 收敛域由极点划分，且不包含任何极点。

### 8.4 逆 Z 变换

**方法一：围线积分（留数法）**

$$
x[n]=\frac{1}{2\pi j}\oint_C X(z)z^{n-1}\,\mathrm{d}z
$$

**方法二：幂级数展开（长除法）**

把 $X(z)$ 展开成 $\sum x[n]z^{-n}$：

- 右边序列按 $z^{-1}$ 的降幂长除；
- 左边序列按 $z$ 的升幂长除。

**方法三：部分分式展开**

将 $X(z)$ 展开为一阶或二阶基本节之和，再查常用变换对。例如

$$
\frac{A}{1-pz^{-1}}
\longleftrightarrow
\begin{cases}
Ap^n u[n], & \lvert z\rvert>\lvert p\rvert\\
-Ap^n u[-n-1], & \lvert z\rvert<\lvert p\rvert
\end{cases}
$$

### 8.5 常用 Z 变换对

| 序列 | Z 变换 | 收敛域 |
|---|---|---|
| $\delta[n]$ | $1$ | 全 $z$ 平面 |
| $u[n]$ | $\dfrac{1}{1-z^{-1}}$ | $\lvert z\rvert>1$ |
| $a^n u[n]$ | $\dfrac{1}{1-az^{-1}}$ | $\lvert z\rvert>\lvert a\rvert$ |
| $-a^n u[-n-1]$ | $\dfrac{1}{1-az^{-1}}$ | $\lvert z\rvert<\lvert a\rvert$ |
| $na^n u[n]$ | $\dfrac{az^{-1}}{(1-az^{-1})^2}$ | $\lvert z\rvert>\lvert a\rvert$ |
| $\cos(\omega_0n)u[n]$ | $\dfrac{1-\cos\omega_0\,z^{-1}}{1-2\cos\omega_0\,z^{-1}+z^{-2}}$ | $\lvert z\rvert>1$ |
| $\sin(\omega_0n)u[n]$ | $\dfrac{\sin\omega_0\,z^{-1}}{1-2\cos\omega_0\,z^{-1}+z^{-2}}$ | $\lvert z\rvert>1$ |

### 8.6 Z 变换定理

| 性质 | 时域 | Z 域 | 收敛域 |
|---|---|---|---|
| 线性 | $ax_1[n]+bx_2[n]$ | $aX_1(z)+bX_2(z)$ | 至少为 $R_1\cap R_2$ |
| 时移 | $x[n-n_0]$ | $z^{-n_0}X(z)$ | $R$（可能去掉 $z=0$ 或 $\infty$） |
| Z 域尺度 | $a^n x[n]$ | $X(z/a)$ | $\lvert a\rvert R$ |
| 时间反转 | $x[-n]$ | $X(1/z)$ | $1/R$ |
| Z 域微分 | $nx[n]$ | $-z\dfrac{\mathrm{d}X(z)}{\mathrm{d}z}$ | $R$ |
| 卷积 | $x_1[n]*x_2[n]$ | $X_1(z)X_2(z)$ | 至少为 $R_1\cap R_2$ |
| 调制 | $x[n]\cos(\omega_0n)$ | $\dfrac{1}{2}\big[X(e^{j\omega_0}z)+X(e^{-j\omega_0}z)\big]$ | — |
| 帕塞瓦尔 | $\displaystyle\sum_{n=-\infty}^{\infty}x[n]h^*[n]$ | $\displaystyle\frac{1}{2\pi j}\oint_C X(z)H^*(1/z^*)z^{-1}\mathrm{d}z$ | — |

> 直观理解：Z 变换是把离散序列“压缩”成一个复变量 $z$ 的函数。$z^{-1}$ 代表一个采样周期的延迟，所以差分方程在 Z 域直接变成代数方程；收敛域则告诉我们这个无穷级数在哪些 $z$ 上“算得出来”。

---

## 第 9 条补充：一阶、二阶数字滤波器

### 9.1 一阶 FIR 低通与高通

一阶 FIR 低通：

$$
h_L[n]=\left\{\frac{1}{2},\frac{1}{2}\right\},
\qquad
H_L(z)=\frac{1+z^{-1}}{2}
$$

$$
H_L(e^{j\omega})=e^{-j\omega/2}\cos\frac{\omega}{2},
\qquad
\lvert H_L(e^{j\omega})\rvert=\cos\frac{\omega}{2}
$$

一阶 FIR 高通：

$$
h_H[n]=\left\{\frac{1}{2},-\frac{1}{2}\right\},
\qquad
H_H(z)=\frac{1-z^{-1}}{2}
$$

$$
H_H(e^{j\omega})=je^{-j\omega/2}\sin\frac{\omega}{2},
\qquad
\lvert H_H(e^{j\omega})\rvert=\sin\frac{\omega}{2}
$$

两者关系：

$$
h_H[n]=(-1)^n h_L[n],
\qquad
H_H(z)=H_L(-z)
$$

即高通可由低通把 $z$ 换成 $-z$ 得到，等价于在 $z$ 平面旋转 $180^\circ$。两者的 3 dB 截止频率都是

$$
\omega_c=\frac{\pi}{2}
$$

### 9.2 一阶 IIR 低通与高通

一阶 IIR 低通：

$$
H_{\mathrm{LP}}(z)=K\frac{1+z^{-1}}{1-\alpha z^{-1}},
\qquad
K=\frac{1-\alpha}{2}
$$

一阶 IIR 高通：

$$
H_{\mathrm{HP}}(z)=K\frac{1-z^{-1}}{1-\alpha z^{-1}},
\qquad
K=\frac{1+\alpha}{2}
$$

两者的设计方程相同：

$$
\alpha=\frac{1-\sin\omega_c}{\cos\omega_c}
$$

低通的零点在 $z=-1$，高通的零点在 $z=1$，极点都在 $z=\alpha$。稳定要求 $\lvert\alpha\rvert<1$。

### 9.3 二阶 IIR 带通

$$
H_{\mathrm{BP}}(z)
=K\frac{1-z^{-2}}{1-\beta(1+\alpha)z^{-1}+\alpha z^{-2}},
\qquad
K=\frac{1-\alpha}{2}
$$

设计方程：

$$
\omega_c=\cos^{-1}\beta,
\qquad
B=\cos^{-1}\!\left(\frac{2\alpha}{1+\alpha^2}\right)
$$

其中 $\omega_c$ 是中心频率，$B$ 是 3 dB 带宽。也可写成

$$
r=\sqrt{\alpha},
\qquad
\cos\theta=\frac{\beta(1+\alpha)}{2\sqrt{\alpha}}
$$

### 9.4 二阶数字陷波器（带阻）

FIR 二阶陷波器：

$$
H_{\mathrm{notch}}(z)=1-2\cos\omega_0\,z^{-1}+z^{-2}
$$

IIR 二阶陷波器：

$$
H_{\mathrm{notch}}(z)
=K\frac{1-2\beta z^{-1}+z^{-2}}{1-\beta(1+\alpha)z^{-1}+\alpha z^{-2}},
\qquad
K=\frac{1+\alpha}{2}
$$

其中

$$
\omega_0=\cos^{-1}\beta,
\qquad
B=\cos^{-1}\!\left(\frac{2\alpha}{1+\alpha^2}\right)
$$

$\omega_0$ 是陷波频率，$B$ 是 3 dB 陷波带宽。

### 9.5 频率响应的画法

- 零点在单位圆上时，该频率处幅度为零；
- 极点靠近单位圆时，该极点对应频率附近幅度出现尖峰；
- 一阶 FIR 低通幅度随 $\omega$ 单调下降，高通单调上升；
- 二阶带通在 $\omega_c$ 处达到最大值，两侧下降；
- 画图时以幅度响应为主，同时标出相位响应的主要趋势（线性相位、非线性相位、相位跳变）。

---

## 第 10 条补充：相位延迟与群延迟

设

$$
H(e^{j\omega})=\lvert H(e^{j\omega})\rvert e^{j\theta(\omega)}
$$

输入 $x[n]=e^{j\omega_0 n}$，输出为

$$
y[n]=e^{j\omega_0 n}H(e^{j\omega_0})
=\lvert H(e^{j\omega_0})\rvert e^{j\omega_0\left(n-\frac{-\theta(\omega_0)}{\omega_0}\right)}
$$

**相位延迟**：

$$
\tau_p(\omega)=-\frac{\theta(\omega)}{\omega}
$$

**群延迟**：

$$
\tau_g(\omega)=-\frac{\mathrm{d}\theta(\omega)}{\mathrm{d}\omega}
$$

若相位响应为线性相位

$$
\theta(\omega)=-\tau\omega
$$

则

$$
\tau_p(\omega)=\tau_g(\omega)=\tau
$$

即所有频率分量延迟相同，波形不失真。

例：二阶 FIR 陷波器

$$
H(e^{j\omega})=e^{-j\omega}(\beta+2\alpha\cos\omega)
$$

其相位为 $\theta(\omega)=-\omega$，因此

$$
\tau_p(\omega)=-\frac{-\omega}{\omega}=1
$$

即延迟 1 个样本。

长度为 $N$ 的线性相位 FIR 滤波器，若冲激响应关于中点对称，则

$$
\tau_p=\tau_g=\frac{N-1}{2}
$$

> 直观理解：相位延迟描述“单个正弦波整体被推后了多少”，群延迟描述“一群频率相近的正弦波组成的包络被推后了多少”。只有线性相位时，两者才相等，包络才不会变形。

---

## 第 11 条补充：零相位响应滤波器

### 11.1 定义

若滤波器的相位响应恒为零：

$$
\theta(\omega)=0,\qquad \forall\omega
$$

则

$$
H(e^{j\omega})=\lvert H(e^{j\omega})\rvert e^{j0}=\lvert H(e^{j\omega})\rvert
$$

即频率响应为实且非负。这种滤波器称为**零相位响应滤波器**。

### 11.2 传输函数与零极点

设 $H(z)$ 为实有理传输函数，则零相位响应滤波器的传输函数为

$$
F(z)=H(z)H(z^{-1})
$$

因为

$$
F(e^{j\omega})=H(e^{j\omega})H(e^{-j\omega})
=\lvert H(e^{j\omega})\rvert^2\ge0
$$

其零点与零点、极点与极点均关于单位圆镜像对称。

### 11.3 冲激响应

若 $h[n]$ 是 $H(z)$ 的冲激响应，则

$$
h[-n]\longleftrightarrow H(z^{-1})
$$

由卷积定理：

$$
f[n]=h[n]*h[-n],
\qquad
f[-n]=h[-n]*h[n]
$$

因此

$$
f[n]=f[-n]
$$

冲激响应关于 $n=0$ 偶对称，说明零相位响应滤波器**一定是非因果系统**。

### 11.4 实现方法

用正反两次滤波实现：

1. $V(z)=H(z)X(z)$；
2. $U(z)=V(z^{-1})$（时间反转）；
3. $W(z)=H(z)U(z)$；
4. $Y(z)=W(z^{-1})$（再时间反转）。

总传输函数为

$$
Y(z)=F(z)X(z)=H(z)H(z^{-1})X(z)
$$

幅度响应为

$$
F(e^{j\omega})=\lvert H(e^{j\omega})\rvert^2
$$

### 11.5 设计步骤

1. 给定零相位系统需要满足的幅度响应 $\lvert H(e^{j\omega})\rvert^2$；
2. 用 $\cos\omega=(z+z^{-1})/2$ 替换，得到

$$
F(z)=H(z)H(z^{-1})=\lvert H(e^{j\omega})\rvert^2\Big|_{\omega=\frac{1}{j}\ln z}
$$

3. 从 $H(z)H(z^{-1})$ 的零极点中选取一半，确定 $H(z)$。

> 直观理解：正着滤一遍、反着再滤一遍，两次的相位一正一负相互抵消，幅度却被平方。代价是必须先知道整段信号，因此不能实时处理。

---

## 第 12 条补充：有限字长效应

课件给出的核心结论：

- 乘法器系数被量化后为 $\hat{b}_n=b_n+\Delta b_n$；
- 系数量化误差会改变滤波器的频率响应，**不同结构受影响的程度不同**；
- FIR 滤波器对系数量化不敏感，运算误差较小（无反馈）；
- IIR 滤波器对系数量化敏感，可能存在**极限环振荡**。

在此基础上按教材补全常考概念：

### 12.1 三个误差来源

1. **输入信号量化**：A/D 把连续幅度变成有限位二进制数；
2. **系数量化**：滤波器系数 $b_k,a_k$ 用有限字长表示；
3. **运算量化**：乘法、加法的结果舍入或截尾。

### 12.2 主要影响

- 频响偏差：系数误差使零极点位置偏移，通带、阻带指标发生变化；
- 输出噪声：舍入误差等效为在系统各处注入噪声，经过系统后形成输出噪声；
- 极限环：IIR 存在反馈，在零输入或恒定输入下可能出现小幅持续振荡；
- 溢出振荡：加法结果超出表示范围时，若不采用饱和运算，可能产生大幅振荡。

### 12.3 减小影响的措施

- 增加字长（最直接）；
- 合理缩放，避免中间结果溢出；
- 采用级联型、并联型等低灵敏度结构，避免高阶直接型；
- 采用饱和运算而不是简单回绕；
- 必要时使用误差反馈、噪声整形。

> 直观理解：有限字长相当于给每个系数和每次运算都加了一点“量化噪声”。FIR 没有反馈，噪声只经过一次；IIR 有反馈，噪声会被反复放大，所以更敏感，甚至自己振荡起来。

---

## 第 15 条补充：窗函数参数表与设计步骤

### 15.1 四种常用窗

矩形窗：

$$
w[n]=1,\qquad -M\le n\le M
$$

汉宁窗：

$$
w[n]=0.5+0.5\cos\frac{\pi n}{M},\qquad -M\le n\le M
$$

汉明窗：

$$
w[n]=0.54+0.46\cos\frac{\pi n}{M},\qquad -M\le n\le M
$$

布莱克曼窗：

$$
w[n]=0.42+0.5\cos\frac{\pi n}{M}+0.08\cos\frac{2\pi n}{M},\qquad -M\le n\le M
$$

### 15.2 参数表

| 窗的类型 | 主瓣宽度 $\Delta_{\mathrm{ML}}$ | 相对旁瓣电平 | 最小阻带衰减 $\alpha_s$ | 过渡带带宽 $\Delta\omega$ |
|---|---|---|---|---|
| 矩形窗 | $4\pi/(2M+1)$ | $13.3$ dB | $21$ dB | $0.92\pi/M$ |
| 汉宁窗 | $8\pi/(2M+1)$ | $31.5$ dB | $44$ dB | $3.11\pi/M$ |
| 汉明窗 | $8\pi/(2M+1)$ | $42.7$ dB | $54$ dB | $3.32\pi/M$ |
| 布莱克曼窗 | $12\pi/(2M+1)$ | $58.1$ dB | $74$ dB | $5.56\pi/M$ |

规律：

- 在窗长相同的情况下，最小阻带衰减与过渡带带宽之间存在折衷；
- 增加窗长**不能**改变最小阻带衰减，最小阻带衰减只与窗的类型有关；
- 增加窗长**可以**减小过渡带带宽。

### 15.3 窗函数法设计步骤

给定指标 $\omega_p,\omega_s,\alpha_p,\alpha_s$：

1. 确定截止频率

$$
\omega_c\approx\frac{\omega_p+\omega_s}{2}
$$

2. 由理想频率响应求 $h_d[n]$；
3. 根据最小阻带衰减 $\alpha_s$ 查表选择窗函数类型；
4. 由过渡带宽度估计窗长：

$$
\Delta\omega=\lvert\omega_s-\omega_p\rvert\approx\frac{c}{M},
\qquad
N=2M+1
$$

5. 加窗：

$$
h_t[n]=h_d[n]w[n]
$$

6. 若需要因果滤波器，把 $h_t[n]$ 右移 $M$ 个样本。

常用理想冲激响应（未移位）：

- 低通：

$$
h_{d,\mathrm{LP}}[n]=\frac{\sin(\omega_c n)}{\pi n}
$$

移位后为

$$
h_{d,\mathrm{LP}}[n-M]=\frac{\sin\big(\omega_c(n-M)\big)}{\pi(n-M)}
$$

- 高通：全通滤波器减去低通滤波器；
- 带通：两个截止频率不同的低通滤波器相减；
- 带阻：全通滤波器减去带通滤波器。

> 直观理解：窗函数就是给无限长的理想冲激响应“开一扇有限宽的窗”。窗越平滑，旁瓣越低，阻带衰减越好；但主瓣越宽，过渡带也越宽。这就是“阻带衰减”和“过渡带宽度”不能同时最优的原因。
