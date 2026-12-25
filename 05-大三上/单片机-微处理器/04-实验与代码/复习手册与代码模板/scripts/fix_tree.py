import re

p = r"D:\cxiazai\单片机复习\md\00_front.md"
s = open(p, encoding="utf-8").read()
new = """**MCS-51 单片机应用系统**

- **① 单片机是什么**（ch1）
  - 定义与特点 → 应用领域 → 局限性 → **开发步骤（5 步）**
- **② 芯片内部硬件**（ch2）——"舞台"
  - **CPU**：运算器（ALU、A、B、PSW）＋ 控制器（PC、IR、ID、时序电路）
  - **存储器**
    - 程序存储器 ROM：片内 4KB（EA 决定用片内还是片外）
    - 片内 RAM 128B：工作寄存器区 00H~1FH ｜ 位寻址区 20H~2FH ｜ 用户区/堆栈 30H~7FH
    - 特殊功能寄存器 SFR：80H~FFH，只能直接寻址
    - 片外：ROM、RAM 各 64KB，地址重叠，靠指令和选通信号区分
  - **引脚**：电源 ｜ 时钟 XTAL1/XTAL2 ｜ 控制 RST、ALE、PSEN、EA ｜ P0~P3（P3 有第二功能）
  - **时序**：时钟周期 → 状态（2 个时钟周期）→ 机器周期（12 个时钟周期）→ 指令周期
  - **最小系统** ＝ 电源 ＋ 晶振 ＋ 复位
- **③ 软件**（ch3、ch4）——"剧本"
  - 7 种寻址方式 → 指令（传送/算术/逻辑/转移/位操作）→ 伪指令（ORG、DB、EQU、END…）
  - 程序结构：顺序、分支、循环、子程序、查表 → **流程图**
- **④ 片内功能部件**（ch5、ch6、ch9）——舞台自带的三个"助手"
  - **中断系统**：5 个源、2 级优先；寄存器 TCON、IE、IP、SCON
  - **定时/计数器**：T0、T1，4 种方式；寄存器 TMOD、TCON
  - **串行口**：4 种方式、SBUF；寄存器 SCON、PCON；双机/多机通信
  - 三者的共同套路：**SFR 设置 → 标志位置 1 → 查询或中断入口**
- **⑤ 对外扩展与接口**（ch7、ch8）——舞台外接的"道具"
  - **三总线**（地址 AB / 数据 DB / 控制 CB）
  - 程序存储器扩展（2764/27128 ＋ 74LS373）｜ 数据存储器扩展（6116/6264）
  - 地址译码（线选 / 74LS138）
  - 简单 I/O：开关、LED ｜ 键盘（独立/矩阵）｜ 数码管显示 ｜ A/D：ADC0809
"""
head = "## 1.1 一棵树\n\n"
i = s.index(head) + len(head)
assert s[i:i + 3] == "```"
j = s.index("```", i + 3) + 3
s = s[:i] + new.rstrip("\n") + s[j:]
open(p, "w", encoding="utf-8").write(s)

b = r"D:\cxiazai\单片机复习\scripts\build.py"
t = open(b, encoding="utf-8").read()
t = t.replace(r"""r'<figure><img alt="\1" src="\2"/><figcaption>\3</figcaption></figure>'""",
              r"""r'<p class="fig" align="center"><img alt="\1" src="\2"/></p><p class="cap" align="center">\3</p>'""")
t = t.replace("figure{margin:14px auto;text-align:center;page-break-inside:avoid}\nfigure img{",
              "p.fig{text-align:center;margin:14px 0 2px;page-break-after:avoid}\np.fig img{")
t = t.replace("figcaption{font-size:13px;color:#555;margin-top:4px}",
              "p.cap{text-align:center;font-size:13px;color:#555;margin:0 0 14px}")
open(b, "w", encoding="utf-8").write(t)
print('class="fig"' in t, "p.cap" in t)
