import os, shutil
import pymupdf
from PIL import Image

ROOT = r"D:\cxiazai\单片机复习"
PDF = os.path.join(ROOT, "src", "wei-chu-li-qi-fu-xi-bi-ji-yuan-tu-pdf.pdf")
OUT = os.path.join(ROOT, "figs")
os.makedirs(OUT, exist_ok=True)
S = os.path.join(ROOT, "slides")

# notes crops: (name, page(1-based), x0,y0,x1,y1 in 110-dpi pixel coords of the 910x1292 renders)
NOTES = [
    ("n_p04_最小系统", 4, 88, 690, 822, 1200),
    ("n_p16_8031中断开关LED", 16, 200, 50, 700, 530),
    ("n_p17_74LS74数据采集", 17, 90, 180, 830, 580),
    ("n_p27_多机通信总线", 27, 88, 40, 822, 372),
    ("n_p27_多机主从结构", 27, 100, 395, 822, 790),
    ("n_p28_双机通信", 28, 88, 125, 822, 308),
    ("n_p33_独立键盘", 33, 70, 60, 600, 560),
    ("n_p34_4x4矩阵键盘", 34, 110, 30, 820, 660),
    ("n_p35_矩阵键盘8x4", 35, 110, 75, 800, 660),
    ("n_p37_数码管与显示接口", 37, 60, 40, 850, 1000),
    ("n_p38_ADC0809接口", 38, 70, 715, 800, 1175),
]
doc = pymupdf.open(PDF)
k = 72 / 110
for name, p, x0, y0, x1, y1 in NOTES:
    page = doc[p - 1]
    clip = pymupdf.Rect(x0 * k, y0 * k, x1 * k, y1 * k)
    page.get_pixmap(dpi=200, clip=clip).save(os.path.join(OUT, name + ".png"))

# slide crops: (name, deck, slide, box or None) box in 1280x960 coords
SLIDES = [
    ("s_ch2_07_内部结构", "ch2MCS-51单片机的结构和原理", 7, None),
    ("s_ch2_12_引脚", "ch2MCS-51单片机的结构和原理", 12, None),
    ("s_ch2_25_存储空间", "ch2MCS-51单片机的结构和原理", 25, None),
    ("s_ch2_30_RAM与SFR", "ch2MCS-51单片机的结构和原理", 30, None),
    ("s_ch2_49_时钟电路", "ch2MCS-51单片机的结构和原理", 49, None),
    ("s_ch2_61_复位电路", "ch2MCS-51单片机的结构和原理", 61, None),
    ("s_ch2_63_P0结构", "ch2MCS-51单片机的结构和原理", 63, None),
    ("s_ch3_16_变址寻址", "ch3_8051指令系统", 16, None),
    ("s_ch3_12_间接寻址", "ch3_8051指令系统", 12, None),
    ("s_ch4_07_流程图符号", "ch4汇编语言程序设计知识", 7, None),
    ("s_ch5_05_中断结构", "ch5中断系统", 5, None),
    ("s_ch5_24_撤除电平请求", "ch5中断系统", 24, None),
    ("s_ch6_13_方式1结构", "ch6定时器及应用", 13, None),
    ("s_ch6_19_TMOD", "ch6定时器及应用", 19, None),
    ("s_ch7_02_三总线", "ch7单片机系统扩展", 2, None),
    ("s_ch7_05_74LS373", "ch7单片机系统扩展", 5, None),
    ("s_ch7_09_2764引脚", "ch7单片机系统扩展", 9, None),
    ("s_ch7_12_16KROM", "ch7单片机系统扩展", 12, None),
    ("s_ch7_16_138全译码", "ch7单片机系统扩展", 16, None),
    ("s_ch7_17_138地址表", "ch7单片机系统扩展", 17, None),
    ("s_ch7_21_6264引脚", "ch7单片机系统扩展", 21, None),
    ("s_ch7_24_8KRAM", "ch7单片机系统扩展", 24, None),
    ("s_ch7_25_32KROM_RAM", "ch7单片机系统扩展", 25, None),
    ("s_ch7_28_开关LED", "ch7单片机系统扩展", 28, None),
    ("s_ch8_06_独立键盘", "ch8应用系统配置及接口技术", 6, None),
    ("s_ch8_08_行列键盘", "ch8应用系统配置及接口技术", 8, None),
    ("s_ch8_12_键扫流程", "ch8应用系统配置及接口技术", 12, None),
    ("s_ch8_17_LED结构", "ch8应用系统配置及接口技术", 17, None),
    ("s_ch8_20_显示流程", "ch8应用系统配置及接口技术", 20, None),
    ("s_ch8_36_0809引脚", "ch8应用系统配置及接口技术", 36, None),
    ("s_ch8_37_0809方案一", "ch8应用系统配置及接口技术", 37, None),
    ("s_ch8_39_0809方案二", "ch8应用系统配置及接口技术", 39, None),
    ("s_ch8_43_0809中断流程", "ch8应用系统配置及接口技术", 43, None),
    ("s_ch8_45_0809查询流程", "ch8应用系统配置及接口技术", 45, None),
    ("s_ch9_06_串行通信示意", "ch9串行通信", 6, None),
    ("s_ch9_10_SCON", "ch9串行通信", 10, None),
    ("s_ch9_38_多机采集", "ch9串行通信", 38, None),
]
for name, deck, n, box in SLIDES:
    im = Image.open(os.path.join(S, deck, "s%03d.png" % n)).convert("RGB")
    if box:
        im = im.crop(box)
    im.thumbnail((1000, 1000))
    im.save(os.path.join(OUT, name + ".png"), optimize=True)
print(len(os.listdir(OUT)))
