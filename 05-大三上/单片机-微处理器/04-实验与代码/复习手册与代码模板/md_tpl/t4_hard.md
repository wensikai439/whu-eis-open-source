# 第五部分　模板库 B：综合题程序

**在树上的位置**：④ 模板层 B。综合题 = 硬件电路 + 程序。这里只讲程序，电路看《历年题详解》第二部分的积木 B1~B7。

每个模板一张卡片：**认题 / 口诀 / 模板 / 换题改哪里 / 坑**。

**总经验**〔补充〕：综合题的程序 = 第三部分 3.1 的骨架 + 3.6 的"源、分、总、等" + 下面某个模板放进"干活"的位置。考场上先把骨架和初始化写满，就已经拿到一半分。

## H1　开关 → LED

- **认题**："开关状态用 LED 显示""K0~K7 接 P1""开关闭合时灯亮"。电路是积木 B2：开关闭合读 0；LED 灌电流接法，口线输出 0 时亮。
- **口诀**〔补充〕：**"先写 1，再读；屏蔽不用的位；送出去。要反过来就加 CPL A。"**

![开关与LED](figs/s_ch7_28_开关LED.png)

*图 5-1　I/O 口直接接开关和 LED〔PPT ch7-28〕*

**模板 A：开关和 LED 在两个口上**（2025 年综合 1 的核心）

```asm
        MOV  P1,#0FFH   ; ① 开关口先写 1
        MOV  A,P1       ; ② 读开关
        ORL  A,#0F8H    ; ③ 只留 K2K1K0，其余置 1（灯灭）
        MOV  P2,A       ; ④ 闭合(0) → 灯亮(0)
```

**模板 B：开关和 LED 在同一个口的高低 4 位**（PPT ch5-27~28、笔记 p15 例 1：P1.4~P1.7 接开关，P1.0~P1.3 接 LED）

```asm
        ORL  P1,#0F0H   ; 高 4 位（开关）写 1
        MOV  A,P1       ; 读入
        SWAP A          ; 开关状态换到低 4 位
        MOV  P1,A       ; 送 LED；高 4 位仍为 1
```

- **换题改哪里**：
    - "开关为 1（断开）时灯亮"：送出前加 `CPL A`（2021 年第 9 题）。
    - 只用几个开关：用 ANL / ORL 处理掉不用的位（3.4）。
    - "每秒读一次"：把这几行放进 H2 或 H3 的"1 秒到了"位置。
- **坑**：
    - **先确定 LED 怎么接，再决定 0 亮还是 1 亮**，电路图和程序要一致。笔记 p16 例 2 的 LED 是阳极接口线、阴极接地（拉电流），所以那里用 `SETB` 点亮，和上面相反。
    - 笔记 p16 同页 `SETB IT0` 注释写"设置电平触发"是错的，IT0 = 1 是**边沿**触发〔PPT ch5-17~18〕。

## H2　定时器查询方式

- **认题**："用查询方式""P1.0 输出方波""每隔 1 秒……"但没要求中断。
- **口诀**〔补充〕：**"等、清、装、干，再回去。"** 等 TF0 → 清 TF0 → 重装初值 → 干活 → 回去等。查询方式下 TF0 要软件清 0〔PPT ch5-23〕。

**模板 A：方波**（2020 年设计 1：P1.0 输出周期 10ms 的方波 → 每 5ms 翻转一次）

```asm
        ORG  0000H
        LJMP MAIN
        ORG  0030H
MAIN:   MOV  TMOD,#01H  ; T0 定时，方式 1
        MOV  TH0,#0ECH  ; 5ms 初值 EC78H
        MOV  TL0,#78H
        SETB TR0        ; 启动
LOOP:   JNB  TF0,LOOP   ; 等：同 JNB TF0,$
        CLR  TF0        ; 清
        MOV  TH0,#0ECH  ; 装
        MOV  TL0,#78H
        CPL  P1.0       ; 干：翻转
        SJMP LOOP
        END
```

**模板 B：1 秒**（2025 年综合 1：每 1 秒读一次开关）

```asm
        MOV  TMOD,#01H
SEC:    MOV  R7,#20     ; 20 × 50ms = 1s
T50:    MOV  TH0,#3CH   ; 50ms 初值 3CB0H
        MOV  TL0,#0B0H
        SETB TR0
        JNB  TF0,$      ; 等 50ms
        CLR  TF0
        CLR  TR0
        DJNZ R7,T50
        ; ---- 到这里正好 1 秒：放 H1 的几行 ----
        SJMP SEC
```

- **换题改哪里**：定时时间改初值（3.8 速查表）；"每秒干什么"改模板 B 的注释处。
- **坑**：
    - **方波周期是定时时间的 2 倍**：周期 10ms 的方波，高、低电平各 5ms，所以定时 5ms 翻转一次〔补充〕。
    - 漏写 `CLR TF0`：下一次 `JNB TF0,$` 直接通过，定时全乱。也可以用 `JBC TF0,NEXT` 一条完成"判断 + 清 0"（笔记 p21~22）。
    - 笔记 p21 例 2 用方式 0、6MHz、1ms，初值 TH0=F0H、TL0=0CH，思路相同；但第 11 行 `#F0H` 应写 `#0F0H`。

## H3　定时器中断方式：秒信号框架

- **认题**："用定时器中断产生秒信号""每秒……一次""中断方式"（2021 年第 9 题、2024 年第 13 题）。
- **口诀**〔补充〕：
    - 主程序：**"源、分、总、等"**（TMOD、初值、R7=20 → ET0 → EA → TR0、SJMP $）。
    - 服务程序：**"压、装、数、干、弹"**：保护现场 → 重装初值 → DJNZ 数 20 次 → 到 1 秒干活 → 恢复现场、RETI。
- **模板**：

```asm
        ORG  0000H
        LJMP MAIN
        ORG  000BH      ; T0 中断入口
        LJMP T0ISR
        ORG  0030H
MAIN:   MOV  SP,#60H
        MOV  TMOD,#01H  ; 源：T0 定时，方式 1
        MOV  TH0,#3CH   ; 50ms
        MOV  TL0,#0B0H
        MOV  R7,#20     ; 20 次 = 1s
        SETB ET0        ; 分
        SETB EA         ; 总
        SETB TR0        ; 启动
        SJMP $          ; 等
;---------- T0 中断服务程序 ----------
T0ISR:  PUSH ACC        ; 压
        PUSH PSW
        MOV  TH0,#3CH   ; 装
        MOV  TL0,#0B0H
        DJNZ R7,EXIT    ; 数：不到 20 次直接返回
        MOV  R7,#20     ; 到 1 秒：重新装 20
        ; ====== 干：每秒做一次的事 ======
        ; 例 1：CPL P1.0（2024-13，每秒翻转）
        ; 例 2：MOV A,P1 / CPL A / MOV P2,A
        ;      （2021-9，每秒读开关显示）
        ; ================================
EXIT:   POP  PSW        ; 弹
        POP  ACC
        RETI
        END
```

- **记法**：`DJNZ R7,EXIT` 就是"**每进 20 次中断，才干一次活**"。
- **换题改哪里**：只改"干"那一段。
- **坑**：
    - R7 的初值在主程序里给。放在服务程序开头赋值，每次都被重置成 20，永远数不到 0〔补充〕。
    - 方式 1 每次中断都要重装 TH0、TL0。
    - "**1 个机器周期宽的正脉冲**"（2024 年第 13 题 000 状态）：`SETB P1.0` 紧跟 `CLR P1.0`。SETB 是单周期指令，高电平正好 1 个机器周期。

**扩展：电子钟**（笔记 p23~24）。在"干"的位置逐级进位：

- **口诀**：**"秒加 1，满 60 清零、分加 1；分满 60 清零、时加 1；时满 24 清零。"**

```asm
        INC  R1         ; 秒 +1
        CJNE R1,#60,EXIT ; 不到 60 直接返回
        MOV  R1,#0      ; 满 60：秒清 0，分 +1
        INC  R2
        CJNE R2,#60,EXIT
        MOV  R2,#0      ; 满 60：分清 0，时 +1
        INC  R3
        CJNE R3,#24,EXIT
        MOV  R3,#0
```

⚠️ 笔记 p24 的电子钟服务程序**没有重装 TH0、TL0**，第二次以后中断间隔就不对了；另外 `#B0H` 应写 `#0B0H`。

## H4　计数 ↔ 定时切换

- **认题**："T0 先对外部脉冲计数，计满 m 个后转为定时""计数和定时交替"（2022 年第 13 题，笔记 p23 例题 3 同题）。
- **口诀**〔补充〕：**"计数 05H，定时 01H，切换只改 TMOD；初值都是 65536 − 个数。"**
- **模板**（计满 m 个脉冲 → LED 亮 1 秒 → 再计数，循环）：

```asm
CNT:    MOV  TMOD,#05H  ; T0 计数，方式 1
        MOV  P1,#0FFH
        MOV  A,P1       ; 读开关得到 m
        CPL  A
        ADD  A,#01H     ; A = 256 - m（求补）
        MOV  TL0,A
        MOV  TH0,#0FFH  ; 初值 = 65536 - m
        SETB TR0
        JNB  TF0,$      ; 等计满 m 个
        CLR  TR0
        CLR  TF0
        CLR  P2.7       ; LED 亮
        MOV  TMOD,#01H  ; 改为定时
        MOV  R2,#20
TIM:    MOV  TH0,#3CH
        MOV  TL0,#0B0H
        SETB TR0
        JNB  TF0,$
        CLR  TR0
        CLR  TF0
        DJNZ R2,TIM     ; 1 秒
        SETB P2.7       ; LED 灭
        SJMP CNT
```

- **坑**：
    - 计数器也是加 1 计数、满了才溢出，所以数 m 个要从 65536 − m 开始。
    - `CPL A` + `ADD A,#01H` 就是"取反加 1 = 求补"，得到 256 − m〔PPT ch3-71〕。
    - 外部脉冲从 T0 引脚（P3.4）进来，P3.4 要先写 1。
    - 笔记 p23 的程序是"定时 1 秒**结束后**才点灯"，而且之后没有熄灯，与"LED 亮 1 秒"不符。顺序应是**先点亮、再定时、定时完熄灭**。

## H5　外部中断

- **认题**："按键接 INT0""每按一次……""外部中断方式"（2025 年综合 2）。
- **口诀**〔补充〕：**"IT 置 1 下降沿；INT0 配 0003H 配 EX0，INT1 配 0013H 配 EX1。"**

| 设置 | 写法 | 含义 |
|---|---|---|
| 触发方式 | `SETB IT0` | **下降沿**触发（考试几乎都用这个） |
| | `CLR IT0` | 低电平触发 |
| 允许 | `SETB EX0`、`SETB EA` | |
| 入口 | INT0 → 0003H；INT1 → 0013H | |

（触发方式〔PPT ch5-17~18〕，入口〔笔记 p12〕。）

- **模板**（2025 年综合 2：每按一次 INT0 上的键，就采集 8 路 A/D）：

```asm
        ORG  0000H
        LJMP MAIN
        ORG  0003H      ; INT0 入口
        LJMP INT0S
        ORG  0030H
MAIN:   MOV  SP,#60H
        SETB IT0        ; 源：下降沿触发
        SETB EX0        ; 分
        SETB EA         ; 总
        SJMP $          ; 等
INT0S:  PUSH ACC
        PUSH PSW
        ; ====== 按一次要做的事，例如 H6 的采集循环 ======
        POP  PSW
        POP  ACC
        RETI
```

- **坑**：用低电平触发时，返回前外部低电平还在，会马上再进中断。笔记 p17 例 3（PPT ch5-31~33）用 74LS74 锁存请求，在服务程序里用 P3.0 发一个负脉冲把请求清掉：

```asm
        CLR  P3.0       ; SD 给低电平：Q=1，撤除请求
        NOP
        NOP
        SETB P3.0       ; 恢复
```

![撤除电平请求](figs/s_ch5_24_撤除电平请求.png)

*图 5-2　撤除外部电平请求信号的方案〔PPT ch5-24〕*

## H6　ADC0809 查询方式

- **认题**："ADC0809""8 路模拟量""电压监测"，并且是查询方式或没说方式（2022 年第 14 题）。电路是积木 B5。
- **口诀**〔补充〕：**"MOVX 写一下就启动，等 EOC，MOVX 读一下就拿到结果。"** DPTR 的低 3 位选通道〔PPT ch8-36~40〕。

![0809 接口（笔记）](figs/n_p38_ADC0809接口.png)

*图 5-3　ADC0809 接口电路〔笔记 p38〕：P2.7 与 WR 经或非门产生 START/ALE，P2.7 与 RD 经或非门产生 OE，EOC 经非门接 INT1。*

- **模板**（8 路采样存入片内 30H 起）：

```asm
        ORG  0000H
        MOV  R0,#30H    ; 存储指针
        MOV  R2,#08H    ; 8 个通道
        MOV  DPTR,#7FF8H ; IN0（P2.7=0，低 3 位=000）
LOOP:   MOVX @DPTR,A    ; ① 启动（要 WR 脉冲，A 任意）
        MOV  R7,#10
        DJNZ R7,$       ; ② 稍等，让 EOC 先变低
WAIT:   JB   P3.3,WAIT  ; ③ 等转换结束（1 = 还没完）
        MOVX A,@DPTR    ; ④ 读结果（RD → OE）
        MOV  @R0,A      ; ⑤ 存
        INC  R0
        INC  DPTR       ; ⑥ 下一个通道
        DJNZ R2,LOOP
        SJMP $
        END
```

- **换题改哪里**：

| 题目条件 | 改动 |
|---|---|
| 通道地址 2000H~2007H（138 的 Y1） | `MOV DPTR,#2000H` |
| 存到片外 RAM | 第 ⑤ 步换成 MOVX，见 H8 |
| EOC 不经非门、直接接 P3.3 | `WAIT: JNB P3.3,WAIT`（EOC 为 0 = 还没完） |
| 只采一个通道 | 去掉循环，DPTR 固定 |

- **坑**：
    - 第 ② 步不能省：启动后 EOC 要过一会儿才变低，马上查询可能读到上一次的"已完成"〔PPT ch8-36〕〔补充〕。
    - 等待用 JB 还是 JNB，按"**等谁变 0 就 JB，等谁变 1 就 JNB**"（第二部分 2.7）。
    - ⚠️ **笔记 p40 查询程序的两处错误**：
        1. `MOV A,P0`：MOV 不产生 RD 信号，OE 无效，读不到结果，必须用 `MOVX A,@DPTR`。
        2. `JNB P3.2,$`：按笔记 p38 自己的图，EOC 经非门接 INT1（**P3.3**），转换完成时引脚为 0，应写 `JB P3.3,$`。

## H7　ADC0809 中断方式

- **认题**："ADC0809……要求用中断方式""EOC 接 INT1"（2021 年第 10 题、2024 年第 14 题）。
- **口诀**〔补充〕：**"主程序只启动第一次；中断里读一个、存一个、启动下一个。"**
- **模板**（2021 年第 10 题：8 路，通道 2000H~2007H，存片内 30H 起）：

```asm
        ORG  0000H
        LJMP MAIN
        ORG  0013H      ; INT1 入口（EOC 接 INT1）
        LJMP INT1S
        ORG  0030H
MAIN:   MOV  SP,#60H
        MOV  R0,#30H    ; 存储指针
        MOV  R2,#08H    ; 通道数
        MOV  DPTR,#2000H ; IN0
        SETB IT1        ; 源：下降沿触发
        SETB EX1        ; 分：用 INT1 就开 EX1
        SETB EA         ; 总
        MOVX @DPTR,A    ; 启动 IN0
        SJMP $          ; 等
;---------- 转换结束中断 ----------
INT1S:  MOVX A,@DPTR    ; 读
        MOV  @R0,A      ; 存
        INC  R0
        INC  DPTR       ; 下一个通道
        DJNZ R2,NEXT    ; 没采完 → 启动下一路
        CLR  EX1        ; 采完：关中断
        RETI
NEXT:   MOVX @DPTR,A    ; 启动下一路
        RETI
        END
```

- **坑**：
    - 一个服务程序里有两个 RETI（采完 / 没采完各一条路），这是合法的〔补充〕。
    - **入口、允许位、引脚三者对上**：INT1 ↔ 0013H ↔ EX1 ↔ P3.3；INT0 ↔ 0003H ↔ EX0 ↔ P3.2。
    - ⚠️ **笔记 p40 中断程序的错误**：
        1. 开头写 `ORG 0003H` / `SJMP MAIN`：复位入口是 **0000H**，应写 `ORG 0000H` / `LJMP MAIN`。
        2. 入口写 `ORG 0013H`（INT1），却 `SETB EX0`（开 INT0）：**入口和允许位对不上**，中断永远进不来。应 `SETB EX1`，并 `SETB IT1`。
        3. 同样用 `MOV A,P0` 读结果，应为 `MOVX A,@DPTR`。
    - 笔记 p39 的中断程序（存片外 A0H~A7H）思路是对的（只是省略了 ORG 入口，`MOV A.#00H` 的点应为逗号），可以对照着看：它用 `MOVX @R0,A` 把结果存进片外 RAM 的低 256 字节。

## H8　ADC0809 + 6264：一个 DPTR 轮流指两处

- **认题**："外扩 6264 和 ADC0809""采样结果存入 6264"（2024 年第 14 题，笔记 p40~41 例 4 同题；2020 打印店卷综合 4）。两边都是片外地址，但只有一个 DPTR。
- **口诀**〔补充〕：**"两份地址各存一对寄存器；用谁就把谁装进 DPH、DPL，用完存回去。"**

**模板 A：查询方式**（2020 打印店卷综合 4：ADC 在 4000H，6264 从 0000H 开始）

```asm
        MOV  R2,#08H
        MOV  R3,#00H    ; 通道号 = 6264 低地址
LOOP:   MOV  DPH,#40H   ; 装 ADC 地址：4000H + R3
        MOV  DPL,R3
        MOVX @DPTR,A    ; 启动
        MOV  R7,#10
        DJNZ R7,$
WAIT:   JB   P3.3,WAIT
        MOVX A,@DPTR    ; 读结果
        MOV  DPH,#00H   ; 装 6264 地址：0000H + R3
        MOV  DPL,R3
        MOVX @DPTR,A    ; 存
        INC  R3
        DJNZ R2,LOOP
```

**模板 B：中断方式、循环 10 轮**（2024 年第 14 题）的服务程序核心：

```asm
INT1S:  MOV  DPH,#7FH   ; 装 ADC 地址
        MOV  DPL,R4     ; R4 = F8H~FFH
        MOVX A,@DPTR    ; 读
        MOV  DPH,R6     ; 装 6264 地址（R6:R7）
        MOV  DPL,R7
        MOVX @DPTR,A    ; 存
        INC  DPTR
        MOV  R6,DPH     ; ★ 存回去
        MOV  R7,DPL
        INC  R4         ; 下一通道
        DJNZ R2,START   ; 本轮 8 路没完
        MOV  R4,#0F8H   ; 一轮结束：回到 IN0
        MOV  R2,#08H
        DJNZ R3,START   ; 10 轮没完
        CLR  EX1
        RETI
START:  MOV  DPH,#7FH
        MOV  DPL,R4
        MOVX @DPTR,A    ; 启动下一次
        RETI
```

（完整程序见《历年题详解》2024 年第 14 题。）

- **坑**：
    - `INC DPTR` 之后一定要 `MOV R6,DPH` / `MOV R7,DPL` **存回去**，否则下次又从旧地址存。
    - 6264 地址用 R6:R7 两个字节保存。本题 80 个数不会超过 00FFH，但数据更多时只存低字节就会出错。
    - ⚠️ **笔记 p41 程序的错误**（照抄会出问题）：
        1. `MOV R1,#F8H`、`MOV R4,#FFH`、`MOV R5,#C0H`：字母开头的十六进制数要补 0。
        2. 7FF8H 的高字节是 **7FH**，笔记写成 FFH；6264 首地址 0000H 的高字节是 **00H**，笔记写成 C0H。
        3. `MOV DPH,FFH` 漏了 `#`，变成"把 FFH 单元的内容送 DPH"。
        4. 每轮结束 `MOV R0,#00H`，下一轮会**覆盖**上一轮，10 轮只剩最后一轮；通道地址 R1 一直加、没有回到 F8H。
        5. 仍然用 `MOV A,P0` 读结果；入口 0003H 与图中 EOC 接 INT1 不一致。

## H9　键盘 + 数码管

- **认题**："独立键盘""矩阵键盘""显示键号""动态显示"（2021 年第 8 题；2020 年设计 3）。电路是积木 B6。
- **键盘口诀**（PPT ch8-12 键扫框图）：**"有键吗 → 延时消抖 → 再确认 → 扫描求键号 → 等松开。"**

![4x4 矩阵键盘](figs/n_p34_4x4矩阵键盘.png)

*图 5-4　4×4 矩阵键盘〔笔记 p34〕：行线输出扫描码，列线读回。*

**模板 A：独立键盘**（每个键一根口线，笔记 p33）

```asm
KEY:    MOV  P1,#0FFH   ; 写 1 作输入
        MOV  A,P1
        CJNE A,#0FFH,K1 ; 不全为 1 → 有键
        SJMP KEY
K1:     LCALL D10MS     ; 消抖
        MOV  A,P1
        CJNE A,#0FFH,K2 ; 再确认
        SJMP KEY        ; 是抖动
K2:     JNB  ACC.0,KEY0 ; 哪一位是 0 就是哪个键
        JNB  ACC.1,KEY1
        ……
```

- ⚠️ 笔记 p33、p36 写的是 `JNZ ACC.0,FUNC1`：JNZ 只能判 A 是否为 0，不能带位。按键按下读到 0，要用 `JNB ACC.0,…`。

**模板 B：3×3 矩阵键盘 + 显示键号**（2021 年第 8 题。P1.0~P1.2 接行，P1.4~P1.6 接列，P2 接共阴极数码管）

- **口诀**〔补充〕：**"行送 0，列读回；哪列是 0，键就在哪列；没找到就换下一行。"**

```asm
KEY:    MOV  P1,#0F8H   ; 三行出 0，列写 1
        MOV  A,P1
        ANL  A,#70H     ; 只看列线 P1.4~P1.6
        CJNE A,#70H,DEB ; 不全为 1 → 有键
        SJMP KEY
DEB:    LCALL D10MS     ; 消抖
        MOV  A,P1
        ANL  A,#70H
        CJNE A,#70H,SCAN ; 再确认
        SJMP KEY
SCAN:   MOV  R2,#0FEH   ; 只让第 0 行为 0
        MOV  R3,#00H    ; 行偏移：0、3、6
ROW:    MOV  P1,R2
        MOV  A,P1
        JNB  ACC.4,COL0 ; 哪列为 0，键就在哪列
        JNB  ACC.5,COL1
        JNB  ACC.6,COL2
        MOV  A,R3       ; 本行没有：偏移 +3
        ADD  A,#03H
        MOV  R3,A
        MOV  A,R2       ; 扫描码左移到下一行
        RL   A
        MOV  R2,A
        CJNE R3,#09H,ROW ; 3 行没扫完
        SJMP KEY
COL0:   MOV  A,#01H
        SJMP GOT
COL1:   MOV  A,#02H
        SJMP GOT
COL2:   MOV  A,#03H
GOT:    ADD  A,R3       ; 键号 = 行偏移 + 列号
        MOV  DPTR,#SEG
        MOVC A,@A+DPTR  ; 查段码（S7）
        MOV  P2,A       ; 显示
WAITR:  MOV  P1,#0F8H   ; 等松开
        MOV  A,P1
        ANL  A,#70H
        CJNE A,#70H,WAITR
        SJMP KEY
SEG:    DB   3FH,06H,5BH,4FH,66H,6DH,7DH,07H,7FH,6FH
```

- **记法**：
    - `MOV P1,#0F8H`：一条指令同时让三行输出 0、其余位写 1 作输入〔补充〕。
    - `ANL A,#70H` 再和 70H 比：只看三根列线，其他位先清掉。
    - **键号 = 行号 × 每行键数 + 列号**（笔记 p35："键值 = 行数乘以列数 + 第多少列"）。程序用 R3 每行加 3，省掉乘法。
- **坑**：
    - 不等松开，按一次会被识别很多次。
    - 笔记 p35~36（8×4 键盘）思路一样，但有三处语法错：`CJNE P2,#FFH,K2`（要先 `MOV A,P2` 再 `CJNE A,#0FFH,K2`）、`POP A`（应为 `POP ACC`）、`JNZ ACC.0,ROW0`（应为 `JNB`）。

**模板 C：动态显示**（笔记 p37~38 例 1，PPT ch8-20 流程）

- **口诀**〔补充〕：**"选一位，送段码，停 1ms，换下一位。"** 段线公用、位线轮流点亮，间隔不超过 20ms，人眼看起来就是同时亮〔PPT ch8-20〕。

```asm
DISP:   MOV  R0,#7EH    ; 显示缓冲区首地址
        MOV  R2,#01H    ; 位选码：先选最右一位
        MOV  DPTR,#TABLE
DL:     MOV  P1,R2      ; 选一位
        MOV  A,@R0      ; 取要显示的数
        MOVC A,@A+DPTR  ; 查段码
        MOV  P0,A       ; 送段码
        ACALL DELAY_1MS ; 停 1ms
        INC  R0
        MOV  A,R2
        JB   ACC.5,DONE ; 6 位都显示过了
        RL   A          ; 换下一位
        MOV  R2,A
        SJMP DL
DONE:   RET
```

（笔记原程序先把位选码放进 A 再 `MOV P1,A`，和这里 `MOV P1,R2` 等效。）

## H10　串行口收发

- **认题**："两个单片机之间传送数据""甲机发送、乙机接收""串行口方式 1"（2020 打印店卷六）。电路是积木 B7：TXD 接对方 RXD，交叉连接，共地。
- **口诀**〔补充〕：
    - 初始化：**"TMOD 20H，TH1、TL1 装同一个初值，SETB TR1；SCON 发 40H、收 50H。"**
    - 发送：**"写 SBUF，等 TI，清 TI。"**
    - 接收：**"等 RI，清 RI，读 SBUF。"**
- **波特率初值**：**TH1 = 256 − fosc ÷ (384 × 波特率)**（SMOD=0）〔PPT ch9-48〕。6MHz、1200 波特：256 − 6000000 ÷ 460800 ≈ 256 − 13 = 243 = **F3H**。
- **模板**（甲机发 10 个数，乙机收）：

```asm
;========== 甲机：发送 ==========
        MOV  TMOD,#20H  ; T1 方式 2（自动重装）
        MOV  TH1,#0F3H
        MOV  TL1,#0F3H
        MOV  PCON,#00H  ; SMOD = 0
        SETB TR1
        MOV  SCON,#40H  ; 方式 1，只发
        MOV  R0,#30H
        MOV  R7,#10
SEND:   MOV  A,@R0
        MOV  SBUF,A     ; 写 SBUF 就开始发
        JNB  TI,$       ; 等发完
        CLR  TI         ; 清 TI
        INC  R0
        DJNZ R7,SEND

;========== 乙机：接收 ==========
        ;（T1 初始化同上）
        MOV  SCON,#50H  ; 方式 1，REN=1 允许接收
        MOV  R0,#40H
        MOV  R7,#10
RECV:   JNB  RI,$       ; 等收到
        CLR  RI         ; 清 RI
        MOV  A,SBUF     ; 读 SBUF
        MOV  @R0,A
        INC  R0
        DJNZ R7,RECV
```

- **记法**：
    - SBUF 一个名字、两个缓冲器：写它是发，读它是收，互不干扰〔PPT ch9-8~9〕。
    - SCON 从高到低是 SM0 SM1 SM2 REN TB8 RB8 TI RI。方式 1 → SM0SM1 = 01 → 0100 0000B = 40H；要收再加 REN=1 → 50H〔PPT ch9-10〕。
- **坑**：TI、RI 硬件不会自动清（查询、中断都一样），漏写 `CLR TI` 程序就停不下来〔PPT ch5-21〕。
