import os
from PIL import Image

ROOT = r"D:\cxiazai\单片机复习"
S = os.path.join(ROOT, "slides")
OUT = os.path.join(ROOT, "figs")
C3 = "ch3_8051指令系统"
C4 = "ch4汇编语言程序设计知识"
C5 = "ch5中断系统"
SLIDES = [
    ("s_ch4_02_语句格式", C4, 2),
    ("s_ch4_03_伪指令", C4, 3),
    ("s_ch3_28_MOV到A", C3, 28),
    ("s_ch3_31_MOV间址", C3, 31),
    ("s_ch3_36_MOVC查表", C3, 36),
    ("s_ch3_40_MOVX", C3, 40),
    ("s_ch3_45_PUSH_POP", C3, 45),
    ("s_ch3_59_SUBB", C3, 59),
    ("s_ch3_72_RL_RR", C3, 72),
    ("s_ch3_80_逻辑小结", C3, 80),
    ("s_ch3_98_JZ_JNZ", C3, 98),
    ("s_ch3_99_CJNE", C3, 99),
    ("s_ch3_102_DJNZ", C3, 102),
    ("s_ch3_106_LCALL", C3, 106),
    ("s_ch3_107_RET_RETI", C3, 107),
    ("s_ch3_117_JC_JNC", C3, 117),
    ("s_ch3_118_JB_JNB", C3, 118),
    ("s_ch5_16_中断注意", C5, 16),
]
for name, deck, n in SLIDES:
    im = Image.open(os.path.join(S, deck, "s%03d.png" % n)).convert("RGB")
    im.thumbnail((1000, 1000))
    im.save(os.path.join(OUT, name + ".png"), optimize=True)
print("ok", len(SLIDES))
