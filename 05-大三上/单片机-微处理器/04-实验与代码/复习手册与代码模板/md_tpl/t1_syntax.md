# 第二部分　语法速成：考试里的指令怎么记、怎么用

**在树上的位置**：① 语法层。

**这一部分的写法**：每条指令一张"卡片"，分四栏：

- **记忆**：把助记符拆成英文单词，看名字就知道它干什么。
- **格式**：只写考试里会用到的格式。
- **考试里的样子**：历年题和笔记里真正出现过的写法，背下来直接套。
- **坑**：最常扣分的地方。

## 2.1 一行指令的四段

![语句格式](figs/s_ch4_02_语句格式.png)

*图 2-1　汇编语句格式〔PPT ch4-2〕：标号：操作码　操作数；注释*

```asm
LOOP:   MOV  A,@R0      ; 注释
│       │    └ 操作数：目的在前，源在后
│       └ 操作码：做什么
└ 标号：名字 + 冒号
```

**三条经验**

- **目的在前、源在后**，读成赋值语句：`MOV A,R0` 就是 "A = R0"〔PPT ch3-6〕。
- **看到 `XXX:` 就知道：有某条跳转指令会跳到这里。** 考试程序里的标号名几乎是固定的，看名字就能猜出作用〔补充〕：

| 标号 | 一般表示 |
|---|---|
| `MAIN` | 主程序开头（`LJMP MAIN` 跳过来） |
| `LOOP` | 循环开头（`DJNZ R7,LOOP` 跳回来） |
| `NEXT` | 跳过几行后的汇合点 |
| `WAIT` | 原地等待（等标志位、等 EOC） |
| `DELAY`、`D10MS` | 延时子程序 |
| `T0INT`、`INT1S` | 中断服务程序 |
| `TAB` | 表格（后面跟 `DB`） |

- 自己写标号时用字母开头，别和指令、寄存器重名（不能叫 `MOV:`、`A:`）。

## 2.2 数和符号的写法

| 写法 | 含义 | 例子 | 易错点 |
|---|---|---|---|
| `#数` | **立即数**：这个数本身 | `MOV A,#30H` → A = 30H | 没有 `#` 就变成"地址" |
| `数`（不带 #） | **直接地址**：这个地址里存的数 | `MOV A,30H` → A = (30H) 单元的内容 | 〔PPT ch3-10〕专门提醒了二者的区别 |
| `…H` | 十六进制 | `3CH`、`0B0H` | **以字母 A~F 开头时前面要补 0**：写 `0B0H`、`0FFH`，不能写 `B0H`、`FFH`（汇编器会把它当成标号）〔补充〕 |
| 不带后缀 | 十进制 | `MOV R7,#20` → 20 次 | `#20` 和 `#20H` 差很多（20 和 32） |
| `…B` | 二进制 | `MOV A,#01010101B` | 和 `55H` 是同一个数 |
| `@` | "寄存器里存的是地址" | `@R0`、`@DPTR`、`@A+DPTR` | 只有 R0、R1、DPTR 能这样用 |
| `$` | **这条指令自己的地址**〔PPT ch3-8〕 | 见下面 | |
| `.` | 某个寄存器的第几位 | `P1.0`、`ACC.7` | 只有可位寻址的寄存器才能这样写 |

**`$` 在考试里只有三种样子**，看到就知道意思：

```asm
        SJMP $          ; 停在这里
        JNB  TF0,$      ; 等 TF0 变成 1
        DJNZ R7,$       ; 原地减到 0（短延时）
```

- `SJMP $`：跳回自己，原地死循环。放在主程序最后，表示"程序到此停住"或"等中断来"。
- `JNB TF0,$`：TF0 还是 0 就跳回自己，所以一直卡在这一行，直到 TF0 变 1 才往下走。
- `DJNZ R7,$`：R7 不断减 1，没减到 0 就跳回自己。
- 口诀〔补充〕：**`$` = "原地"，跳到 `$` = "卡在这一行"。**

## 2.3 认识"演员"：程序里出现的寄存器

| 名字 | 是什么 | 你要记住的 |
|---|---|---|
| **A**（也写 ACC） | 累加器，8 位 | 几乎所有运算都要经过 A，结果也放回 A〔PPT ch3-52〕。**片外 RAM 和 ROM 表格只能和 A 打交道** |
| **B** | 8 位辅助寄存器 | 只在乘除法里出场：`MUL AB`、`DIV AB` |
| **R0~R7** | 工作寄存器 | 当计数器、暂存器；**只有 R0、R1 能当指针**（`@R0`、`@R1`）〔PPT ch3-7〕 |
| **DPTR**（= DPH + DPL） | 16 位数据指针 | 访问片外 RAM、ADC0809、ROM 表格时当指针；DPH、DPL 可以分开赋值 |
| **SP** | 堆栈指针 | 复位后 SP = 07H，程序开头常写 `MOV SP,#60H`〔PPT ch2-34〕 |
| **PSW** | 标志寄存器 | 最常用 **CY**（进位/借位，也写 C）和 **OV**（有符号溢出） |
| **P0~P3** | 4 个 I/O 口 | 可以整体读写（`MOV P1,A`），也可以按位读写（`SETB P1.0`） |
| TMOD、TCON、IE、SCON… | 控制寄存器（SFR） | **只能直接寻址**，不能用 `@R0` 访问〔PPT ch3-14〕〔笔记 p09〕 |

**什么时候写 A，什么时候写 ACC**〔补充〕：

- 普通运算写 `A`：`MOV A,R0`、`ADD A,#5`。
- **取某一位**和**进出堆栈**写 `ACC`：`JB ACC.7,NEG`、`PUSH ACC`、`POP ACC`。不能写 `A.7`、`PUSH A`（笔记 p36 的 `POP A` 是错的）。

## 2.4 7 种寻址方式："数从哪里来"

考试问寻址方式时，只看**源操作数**长什么样：

| 源操作数长这样 | 寻址方式 | 例子 | 考试里用来干什么 |
|---|---|---|---|
| `#数` | 立即寻址 | `MOV A,#30H` | 赋初值 |
| 一个地址或 SFR 名 | 直接寻址 | `MOV A,30H`、`MOV TMOD,#01H` | 访问固定单元、设置 SFR |
| `R0~R7`、`A` | 寄存器寻址 | `MOV A,R0` | 计数器、暂存 |
| `@R0`、`@R1`、`@DPTR` | 寄存器间接寻址 | `MOV A,@R0` | **循环处理一块数据** |
| `@A+DPTR`、`@A+PC` | 变址寻址 | `MOVC A,@A+DPTR` | **查表** |
| 一个标号 | 相对寻址 | `SJMP LOOP` | 跳转 |
| `P1.0`、`ACC.7` 这样的位 | 位寻址 | `SETB P1.0` | 开关、LED、标志位 |

![间接寻址](figs/s_ch3_12_间接寻址.png)

*图 2-2　寄存器间接寻址〔PPT ch3-12〕：`MOV A,@R0` 取的是 R0 指向的单元，`MOV A,R0` 取的是 R0 本身。*

![变址寻址](figs/s_ch3_16_变址寻址.png)

*图 2-3　变址寻址〔PPT ch3-16〕：DPTR 指向表首 0300H，A=02H，取出 0302H 单元的内容（4，即 2²），这就是"查表求平方"。*

## 2.5 传送指令

### 先看一张拆字表

51 的助记符都是英文缩写，拆开就懂〔补充〕：

| 字母 | 英文 | 意思 | 出现在 |
|---|---|---|---|
| J | Jump | 跳 | 所有跳转指令 |
| N | Not | 不 | JNZ、JNC、JNB、CJNE、DJNZ |
| Z | Zero | （A）为 0 | JZ、JNZ、DJNZ |
| C | Carry | 进位标志 CY | JC、JNC、ADDC |
| B | Bit | 某一位 | JB、JNB、JBC、SETB |
| E | Equal | 相等 | CJNE |
| D | Decrement | 减 1 | DJNZ |
| X | eXternal | 片外 | MOVX |
| C（在 MOVC 里） | Code | 程序存储器 ROM | MOVC |
| S / A / L | Short / Absolute / Long | 短 / 2KB 页内 / 长 | SJMP、AJMP、LJMP、ACALL、LCALL |
| I | Interrupt | 中断 | RETI |

### MOV　片内传送

- **记忆**：MOVe，搬。读成赋值语句："目的 = 源"。
- **格式**：`MOV 目的,源`
- **考试里的样子**：

```asm
        MOV  SP,#60H    ; 设堆栈
        MOV  TMOD,#01H  ; 设定时器方式
        MOV  TH0,#3CH   ; 装初值
        MOV  R0,#30H    ; 指针指向 30H
        MOV  R7,#10     ; 计数 10 次
        MOV  A,@R0      ; 取指针指向的数
        MOV  @R1,A      ; 存到指针指向处
        MOV  A,P1       ; 读开关
        MOV  P1,A       ; 输出到 LED
```

- **坑**：
    - 有 `#` 是数，没 `#` 是地址：`MOV A,#30H` 和 `MOV A,30H` 完全不同。
    - 两个 R 之间不能直接传：没有 `MOV R1,R0`，要经过 A。
    - 两个 `@` 之间也不能直接传：没有 `MOV @R0,@R1`。

![MOV 指令](figs/s_ch3_28_MOV到A.png)

*图 2-4　以 A 为目的的 MOV〔PPT ch3-28〕：源可以是 Rn、direct、@Ri、#data。*

### MOVX　片外传送（片外 RAM、ADC0809）

- **记忆**：MOV + eXternal = **"搬片外的"**。只认 A 和 DPTR 这一对。
- **格式**：只有 `MOVX A,@DPTR`（读）和 `MOVX @DPTR,A`（写）两种常用。另有 `@R0`、`@R1` 的版本，只能访问片外低 256 字节。
- **考试里的样子**：

```asm
        MOV  DPTR,#2000H ; 指向片外单元或 ADC 通道
        MOVX A,@DPTR    ; 读片外 RAM / 读 ADC 结果
        MOVX @DPTR,A    ; 写片外 RAM / 启动 ADC
        INC  DPTR       ; 指针加 1
```

- **坑**：
    - **片外 → 片内必须两步**：先 `MOVX A,@DPTR`，再 `MOV @R0,A`〔PPT ch3-41~44〕。
    - **ADC0809 只能用 MOVX**：`MOVX @DPTR,A` 产生 WR 负脉冲去启动，`MOVX A,@DPTR` 产生 RD 负脉冲去读，A 里原来是什么无所谓。笔记 p40 写 `MOV A,P0` 读结果是错的，MOV 不产生 RD 信号。

![MOVX](figs/s_ch3_40_MOVX.png)

*图 2-5　A 与片外 RAM 传送〔PPT ch3-40〕：执行 `MOVX A,@DPTR` 时 RD 变低，执行 `MOVX @DPTR,A` 时 WR 变低。*

### MOVC　查表

- **记忆**：MOV + Code = **"搬程序存储器里的"**，也就是读 `DB` 造的表。
- **格式**：`MOVC A,@A+DPTR`（考试用这个就够）
- **考试里的样子**：

```asm
        MOV  DPTR,#TAB  ; DPTR 指向表头
        MOV  A,R2       ; A = 第几项（从 0 数）
        MOVC A,@A+DPTR  ; A = 表里第 A 项的值
        ...
TAB:    DB   3FH,06H,5BH,4FH ; 段码 0~3
```

- **记法**：**A 进去是"第几项"，出来是"那一项的值"。**
- **坑**：表格只能用 MOVC 读，用 MOV 读到的是片内 RAM 的同号单元。

![MOVC](figs/s_ch3_36_MOVC查表.png)

*图 2-6　查表指令〔PPT ch3-36〕：A 当变址寄存器，DPTR 当基址寄存器。*

### XCH、SWAP　交换

- **记忆**：XCH = eXCHange，两个数**对调**；SWAP = 交换，A 的**高 4 位和低 4 位对调**。
- **考试里的样子**：

```asm
        XCH  A,@R1      ; A 与 (R1) 对调：排序时交换两个数
        SWAP A          ; 3AH → A3H
        ANL  A,#0FH     ; 和 SWAP 连用：取出原来的高 4 位
```

- **用途**：XCH 用在排序里（2021 年第 6 题）。SWAP 用在压缩 BCD 码的拆分与合并（2024 年第 11 题、2025 年程序 2）〔PPT ch3-48~49、ch3-74〕。

### MOV DPTR　16 位赋值

- `MOV DPTR,#2000H` 是唯一一条 16 位传送指令〔PPT ch3-35〕，等价于 `MOV DPH,#20H` 加上 `MOV DPL,#00H`。
- 要在两个片外地址之间来回切换时（ADC + 6264），就分开写 DPH、DPL（第五部分 H8）。

## 2.6 算术、逻辑、位操作指令

### ADD、ADDC　加法

- **记忆**：ADD 加；ADDC = ADD with Carry，**连进位一起加**。
- **考试里的样子**：

```asm
        ADD  A,@R0      ; 低字节相加
        ADDC A,@R1      ; 高字节相加，带上低字节的进位
        ADD  A,#30H     ; 0~9 变成 ASCII '0'~'9'
```

- **坑**：结果超过 FFH 时 CY = 1，A 只留低 8 位。多字节求和的高字节必须用 ADDC〔PPT ch3-57~58〕。

### SUBB　减法（也用来比大小）

- **记忆**：SUBtract with Borrow，**连借位一起减**：A = A − 源 − CY。51 没有不带借位的减法。
- **考试里的样子**：

```asm
        CLR  C          ; 先清借位
        SUBB A,30H      ; A - (30H)
        JC   LESS       ; CY=1：不够减，说明 A 小
```

- **坑**：**SUBB 前面一定写 `CLR C`**，否则会多减一个 CY〔PPT ch3-59〕。

![SUBB](figs/s_ch3_59_SUBB.png)

*图 2-7　带借位减法〔PPT ch3-59〕：底部红字提醒单字节相减前要先清 C。*

### INC、DEC　加 1、减 1

- **记忆**：INCrement 加 1，DECrement 减 1。
- **考试里的样子**：`INC R0`、`INC DPTR`（指针后移）；`INC R6`（计数加 1）。
- **坑**：
    - **不影响 CY**：FFH 加 1 变成 00H，CY 不会变成 1。所以 INC 只用来改指针和计数〔PPT ch3-63~64〕。
    - 有 `INC DPTR`，没有 `DEC DPTR`。

### MUL、DIV　乘除（拆、合十进制位）

- **记忆**：都固定用 A 和 B。MUL：**积的低 8 位在 A，高 8 位在 B**。DIV：**商在 A，余数在 B**。
- **考试里的样子**（二进制 ↔ BCD）：

```asm
        MOV  B,#10
        DIV  AB         ; A = 十位，B = 个位
        ...
        MOV  B,#10
        MUL  AB         ; A = 十位 × 10
```

- **坑**：B 要先装好除数或乘数〔PPT ch3-61~62〕。

`DA A`（十进制调整）只能紧跟在 ADD/ADDC 后面，历年题里几乎不考。

### ANL、ORL、XRL　按位与、或、异或

- **记忆**：AND / OR / XOR + L（Logic）。口诀〔PPT ch3-80〕：**"与 0 清，或 1 置，异或 1 反。"** 掩码里写 1 的位就是要动的位（ANL 相反，写 0 的位被清掉）。
- **考试里的样子**：

```asm
        ANL  A,#0FH     ; 只留低 4 位
        ANL  A,#0F0H    ; 只留高 4 位
        ORL  A,#30H     ; 0~9 变 ASCII（同 ADD #30H）
        ORL  P1,#0FH    ; 低 4 位置 1（作输入前写 1）
        XRL  P1,#01H    ; P1.0 取反
```

![逻辑小结](figs/s_ch3_80_逻辑小结.png)

*图 2-8　逻辑运算特点小结〔PPT ch3-80〕：与运算屏蔽（用 0），或运算置一（用 1），异或运算取反（用 1）。*

### SETB、CLR、CPL　位操作

- **记忆**：SETB = SET Bit，置 1；CLR = CLeaR，清 0；CPL = ComPLement，取反。
- **考试里的样子**（综合题初始化几乎全是这几行）：

```asm
        SETB EA         ; 开总中断
        SETB ET0        ; 开 T0 中断
        SETB EX1        ; 开外部中断 1
        SETB IT1        ; INT1 下降沿触发
        SETB TR0        ; 启动 T0
        CLR  TF0        ; 查询方式：手动清溢出标志
        CLR  C          ; SUBB 前清借位
        CPL  P1.0       ; P1.0 取反：方波、LED 闪烁
        CLR  A          ; A 清 0
```

- **坑**：SETB 只能对位用，没有 `SETB A`。CLR 和 CPL 既能对位，也能对 A。

### RL、RR、RLC、RRC　循环移位

- **记忆**：Rotate Left / Right，循环左移 / 右移；带 C 的表示**把 CY 也串进圈里**一起转。
- **考试里的样子**（流水灯）：

```asm
        MOV  A,#0FEH    ; 1111 1110：最低位的灯亮
LOOP:   MOV  P1,A
        ACALL DELAY
        RL   A          ; 那个 0 左移一位
        SJMP LOOP
```

- **坑**：只能对 A 操作〔PPT ch3-72~74〕。

![移位](figs/s_ch3_72_RL_RR.png)

*图 2-9　循环左移 / 右移〔PPT ch3-72〕：流水灯就是靠 `RL A` 把那个"0"一位一位往前推。*

## 2.7 转移指令

### 一张表决定用哪条

考试写程序时，先问自己"我要根据什么跳"，再查下表〔补充〕：

| 我要根据什么跳 | 用 | 例子 |
|---|---|---|
| 无条件，跳近处 | `SJMP` | `SJMP LOOP` |
| 无条件，入口跳到主程序或中断服务 | `LJMP` | `LJMP MAIN` |
| A 是不是 0 | `JZ` / `JNZ` | `JZ ZERO` |
| 某一位是 1 还是 0 | `JB` / `JNB` | `JNB TF0,$` |
| 两个数相不相等、谁大 | `CJNE` + `JC` / `JNC` | `CJNE A,#80H,$+3` |
| 刚才的加减有没有进位、借位 | `JC` / `JNC` | `JC LESS` |
| 循环做 N 次 | `DJNZ` | `DJNZ R7,LOOP` |

### SJMP、LJMP、AJMP　无条件跳转

- **记忆**：S = Short 短跳，L = Long 长跳，A = Absolute（同一个 2KB 页内跳）。
- **考试里的样子**：

```asm
        ORG  0000H
        LJMP MAIN       ; 复位入口：长跳到主程序
        ORG  000BH
        LJMP T0INT      ; 中断入口：长跳到服务程序
        ...
        SJMP LOOP       ; 回到循环开头
        SJMP NEXT       ; 跳过下面几行
        SJMP $          ; 停在这里
```

- **经验**〔补充〕：**入口用 LJMP，程序内部用 SJMP。** 考试程序都很短，SJMP 的范围（前后约 128 字节）一定够〔PPT ch3-87~91〕。课件和笔记里常见的 `AJMP MAIN` 也对，但写 LJMP 不用操心范围。

### JZ、JNZ　看 A 是不是 0

- **记忆**：J + Z（Zero）= **"A 是 0 就跳"**；J + N + Z = **"A 不是 0 就跳"**。
- **格式**：`JZ 标号`、`JNZ 标号`
- **考试里的样子**：

```asm
        MOVX A,@DPTR
        JZ   ZERO       ; 取到的数是 0（统计 0 的个数）
        MOV  A,P1
        ANL  A,#0FH
        JNZ  KEY        ; 低 4 位不全为 0
```

- **坑**：**只看 A**〔PPT ch3-98〕。想判断 R0 是不是 0，要先 `MOV A,R0`。判断某一位要用 JB/JNB，`JNZ ACC.0` 是错的写法（笔记 p33、p36）。

![JZ](figs/s_ch3_98_JZ_JNZ.png)

*图 2-10　累加器 A 判零转移〔PPT ch3-98〕*

### JB、JNB、JBC　看某一位

- **记忆**：
    - JB = Jump if Bit：**这一位是 1 就跳**。
    - JNB = Jump if Not Bit：**这一位不是 1（是 0）就跳**。
    - JBC = Jump if Bit, then Clear：**是 1 就跳，顺手把它清 0**。
- **格式**：`JB 位,标号`、`JNB 位,标号`、`JBC 位,标号`。中间的"位"写 `TF0`、`P3.3`、`ACC.7` 这样的位名。
- **考试里的样子**（全部来自历年题和笔记）：

```asm
        JNB  TF0,$      ; 等 T0 溢出（查询定时）
        JB   P3.3,$     ; 等 ADC 转换结束（EOC 经反相器）
        JNB  TI,$       ; 等串口发完一个字节
        JNB  RI,$       ; 等串口收到一个字节
        JB   ACC.7,NEG  ; 最高位是 1：负数
        JNB  P1.0,KEY   ; P1.0 是 0：键按下
        JBC  TF0,NEXT   ; 溢出了就跳，同时清 TF0
```

- **最实用的口诀**〔补充〕：**"等谁变 1，就 `JNB 谁,$`；等谁变 0，就 `JB 谁,$`。"** 意思是条件还没满足就一直卡在这一行（`$` = 原地）。例如：
    - 等 TF0 溢出（变 1）→ `JNB TF0,$`
    - ADC 转换中 P3.3 为 1，转换结束变 0 → `JB P3.3,$`
- **坑**：
    - 查询方式等到 TF0 = 1 之后，要自己 `CLR TF0`，否则下次一进来就直接通过。用 `JBC TF0,…` 可以一步完成"判断 + 清 0"。
    - 位名要写对：`ACC.7` 不能写 `A.7`。

![JB](figs/s_ch3_118_JB_JNB.png)

*图 2-11　判位变量转移〔PPT ch3-118〕：JB 位为 1 跳，JNB 位为 0 跳。*

### JC、JNC　看进位 CY

- **记忆**：J + C（Carry）= **"CY 是 1 就跳"**；JNC = **"CY 是 0 就跳"**。
- **考试里的样子**：它几乎总是跟在 CJNE 或 SUBB 后面，用来判断大小。

```asm
        CJNE A,30H,$+3  ; 比较 A 和 (30H)
        JC   LESS       ; A < (30H)
        ...
        CLR  C
        SUBB A,#100
        JNC  BIG        ; 够减：A ≥ 100
```

- **记法**：**CY = 1 就是"小了"（不够减）**，所以 `JC` 跳向"小于"的分支〔PPT ch3-117〕。

![JC](figs/s_ch3_117_JC_JNC.png)

*图 2-12　判 CY 转移〔PPT ch3-117〕：CY=1 时 JC 转移，CY=0 时 JNC 转移。*

### CJNE　比较：不相等就跳，顺便用 CY 比大小

- **记忆**：Compare, Jump if Not Equal：**比一比，不相等就跳**。
- **格式**：只有 4 种：

```asm
        CJNE A,direct,标号
        CJNE A,#data,标号
        CJNE Rn,#data,标号
        CJNE @Ri,#data,标号
```

- **CY 怎么看**：CJNE 在内部做"甲 − 乙"，只看借位，不保存结果〔PPT ch3-101〕。
    - **甲 < 乙 → 有借位 → CY = 1**
    - **甲 ≥ 乙 → 无借位 → CY = 0**
    - 口诀〔补充〕：**"前小借位 CY 一"。**
- **考试里的样子**：

```asm
        CJNE A,#24H,LOOP ; 不是 24H 就继续找（查找）
        CJNE A,#0FFH,KEY ; 不是 FFH：有键按下
        CJNE R2,#60,NEXT ; 秒计数没到 60
        CJNE A,#80H,$+3 ; 只为得到 CY
        JNC  BIG        ; A ≥ 80H
```

- **`$+3` 是什么**：CJNE 这条指令占 3 个字节，`$+3` 就是"下一条指令"。意思是"不管等不等都往下走"，只是借 CJNE 设置一下 CY，再交给下一行的 JC/JNC 去判断〔补充〕。
- **三路分支的标准写法**（相等、小于、大于）：

```asm
        CJNE A,30H,NEQ  ; 不相等才跳
        SJMP EQUAL      ; 相等
NEQ:    JC   LESS       ; A < (30H)
        ...             ; 这里是 A > (30H)
```

- **坑**：
    - 第一个操作数不能是端口：没有 `CJNE P2,#0FFH,…`。要先 `MOV A,P2`（笔记 p35 写错了）。
    - ⚠️ **笔记 p05 把 CY 写反了**：笔记写"若 Rn<#data，Cy=0；若 Rn>#data，Cy=1"。按课件 ch3-99，应当是 Rn<#data 时 CY=1。笔记 p07 程序第 8 行的注释也跟着写反了，但那段**代码**是对的（下一行用 `JC` 跳到"小于 100"的分支）。考试照课件写。

![CJNE](figs/s_ch3_99_CJNE.png)

*图 2-13　比较转移指令〔PPT ch3-99〕：右栏写明，(direct) < (A) 时 CY=0；(direct) > (A) 时 CY=1；相等时不跳转，CY=0。*

### DJNZ　循环计数

- **记忆**：Decrement, Jump if Not Zero：**减 1，还不是 0 就跳回去**。
- **格式**：`DJNZ Rn,标号`，或 `DJNZ 直接地址,标号`
- **考试里的样子**：

```asm
        MOV  R7,#10     ; 循环 10 次
LOOP:   ...             ; 循环体
        DJNZ R7,LOOP
        DJNZ R7,$       ; 原地减到 0：短延时
        DJNZ 30H,LOOP   ; 用 RAM 单元当计数器
```

- **记法**〔补充〕：**R7 装几，循环体就做几次。**
- **坑**：
    - 初值为 0 时，0 − 1 = FFH，**一共循环 256 次**（2021 年分析题 5 就考这个）〔笔记 p06〕。
    - DJNZ 本身要 2 个机器周期〔笔记 p38〕，算软件延时时要用到。

![DJNZ](figs/s_ch3_102_DJNZ.png)

*图 2-14　循环转移指令〔PPT ch3-102〕：先减 1，再根据结果是否为 0 决定是否转移。*

## 2.8 子程序调用与堆栈

### ACALL、LCALL、RET、RETI

- **记忆**：CALL 调用；A / L 同跳转指令（页内 / 长）。RET = RETurn 返回；RETI = RETurn from Interrupt，**中断返回**。
- **考试里的样子**：

```asm
        LCALL DELAY     ; 调用延时子程序
        ...
DELAY:  MOV  R7,#250
        DJNZ R7,$
        RET             ; 子程序以 RET 结尾
T0INT:  ...
        RETI            ; 中断服务以 RETI 结尾
```

- **配对口诀**〔补充〕：**"CALL 进来 RET 走，中断进来 RETI 走。"** 两者不能互换〔PPT ch5-16〕。

![LCALL](figs/s_ch3_106_LCALL.png)

*图 2-15　长调用指令〔PPT ch3-106〕：先 PC+3，再把断点 PC 的低 8 位、高 8 位依次压栈，最后把子程序地址送 PC。*

![RET](figs/s_ch3_107_RET_RETI.png)

*图 2-16　返回指令〔PPT ch3-107〕：RET 从堆栈弹出断点；RETI 还要清除中断优先级状态位。*

### PUSH、POP　进栈、出栈

- **记忆**：PUSH 推进去，POP 弹出来。**后进先出**，像一摞盘子。
- **考试里的样子**（中断服务程序的头和尾）：

```asm
T0INT:  PUSH ACC        ; 保护现场
        PUSH PSW
        ...             ; 干活
        POP  PSW        ; 恢复现场：倒着弹
        POP  ACC
        RETI
```

- **坑**：
    - 只能写直接地址：写 `PUSH ACC`、`PUSH PSW`、`PUSH DPH`；保存 R0 写 `PUSH 00H`。没有 `PUSH A`、`POP A`。
    - **先 PUSH 的后 POP**，顺序反了会把 A 和 PSW 的值换错。

![PUSH POP](figs/s_ch3_45_PUSH_POP.png)

*图 2-17　栈操作指令〔PPT ch3-45〕：PUSH 先 SP+1 再存；POP 先取再 SP−1。*

**考"算 SP 和栈内容"时这样推**（笔记 p06 的例子）：

```asm
        MOV  SP,#18H
        MOV  A,#30H
        MOV  DPTR,#1000H
        PUSH ACC        ; SP=19H，(19H)=30H
        PUSH DPH        ; SP=1AH，(1AH)=10H
        PUSH DPL        ; SP=1BH，(1BH)=00H
        POP  DPL        ; DPL=00H，SP=1AH
        POP  DPH        ; DPH=10H，SP=19H
        POP  ACC        ; A=30H，SP=18H
```

- PUSH：SP 先加 1 再存；POP：先取再 SP 减 1。
- `LCALL` 会自动压 2 个字节（SP+2），`RET` 弹 2 个字节（SP−2）。2022 年第 12 题、2020 年简答 1 都考这个〔笔记 p09~10〕。

## 2.9 伪指令

- **记忆**：伪指令是**写给汇编器看的**，单片机不执行它〔PPT ch4-3~6〕。

| 伪指令 | 记忆 | 考试里的样子 |
|---|---|---|
| `ORG` | ORiGin，起点："下面的代码从这个地址开始放" | `ORG 0000H`、`ORG 000BH`、`ORG 0030H` |
| `END` | 结束 | 程序最后一行 |
| `DB` | Define Byte，在 ROM 里存一串字节 | `TAB: DB 3FH,06H,5BH` |
| `DW` | Define Word，按 16 位存 | 很少考 |
| `EQU` | EQUal，起名字 | `COUNT EQU 20` |
| `BIT` | 给一位起名字 | `LED BIT P1.0` |

![伪指令](figs/s_ch4_03_伪指令.png)

*图 2-18　伪指令〔PPT ch4-3〕：ORG 定位、DB 定义字节、DW 定义字。*

- **坑**：
    - DB 造的表在 ROM 里，只能用 MOVC 读，不能给 RAM 赋初值〔PPT ch4-4〕。
    - 表格放在程序最后，**前面必须是 `SJMP $`、`RET` 或跳转**，否则 CPU 会顺序执行到表格里去〔补充〕。
