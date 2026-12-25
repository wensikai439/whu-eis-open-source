# -*- coding: utf-8 -*-
from __future__ import annotations

import ast
import zipfile
from datetime import datetime, timezone
from pathlib import Path
import re
from xml.sax.saxutils import escape
from PIL import Image


OUT_BASENAME = "高频电子线路_一体化总复习一册_4-8章"
DEFAULT_VERSION = 1

A4_W = 11906
A4_H = 16838
MARGIN = 900
CONTENT_W = A4_W - 2 * MARGIN
EMU_PER_INCH = 914400


CHAPTER_VAR_GLOSSARY: dict[str, list[tuple[str, str, str, str]]] = {
    "第4章": [
        ("θc", "导通角", "rad（无量纲）", "导通越窄，脉冲越尖，高次谐波越强"),
        ("g0, g1", "脉冲分解直流分量/基波分量系数", "无量纲", "一个管直流，一个管基波，先分再算"),
        ("VCC", "集电极电源电压", "V", "电源“给上限”，决定最大摆幅天花板"),
        ("Pc", "集电极耗散功率", "W", "温升直接看它，效率和安全都绕不过"),
        ("Po", "输出有效功率", "W", "真正送到负载的有用功"),
        ("ηc", "集电极效率", "无量纲", "η=Po/Pdc，一眼先判应在0~1"),
        ("Rp", "谐振回路等效并联电阻", "Ω", "选频网络“看到”的负载大小"),
    ],
    "第5章": [
        ("Aβ", "环路增益", "无量纲", "起振靠幅度，稳振靠非线性把Aβ拉回1"),
        ("φA+φβ", "环路总相位", "rad 或 °", "相位闭合才可能自激"),
        ("Q", "品质因数", "无量纲", "Q越高频率越稳但起振更挑剔"),
        ("f0", "振荡频率", "Hz", "由选频网络定，不是晶体管随便定"),
        ("gm", "跨导", "S", "把电压扰动变成电流，是能量补偿来源"),
    ],
    "第6章": [
        ("uΩ, uc", "调制信号/载波信号", "V", "先分慢变量和快变量再展开"),
        ("ma", "调幅指数", "无量纲", "包络深浅，过调制阈值在ma>1"),
        ("PUSB/PLSB", "上下边带功率", "W", "对称调制时两边带等功率"),
        ("B", "AM带宽", "Hz", "双边带宽=2fm,max"),
        ("ηAM", "AM效率", "无量纲", "载波不带信息，ma越高效率通常越高"),
    ],
    "第7章": [
        ("fLO", "本振频率", "Hz", "超外差核心：先搬再滤再检"),
        ("fIF", "中频", "Hz", "选择折中频点，兼顾镜像抑制与实现难度"),
        ("fimg", "镜像频率", "Hz", "与有用信号同时进混频器但要被前置滤掉"),
        ("G", "增益", "无量纲或dB", "线性乘法在频域等价“平移并缩放”"),
        ("NF", "噪声系数", "无量纲或dB", "第一级决定系统噪声底"),
    ],
    "第8章": [
        ("kf", "频偏灵敏度", "Hz/V", "输入电压每变1V，频偏变多少"),
        ("Δf", "峰值频偏", "Hz", "FM最关键幅度指标"),
        ("mf", "调频指数", "无量纲", "mf=Δf/fm，决定旁瓣多少与带宽"),
        ("βp", "相位调制指数", "rad", "PM里直接看相位摆幅"),
        ("BCarson", "Carson带宽", "Hz", "工程速算：2(Δf+fm,max)"),
    ],
}

CHAPTER_VAR_HINTS: dict[str, str] = {
    "第4章": "先盯 η=Po/Pdc（无量纲）与功率守恒，再去拆导通角与谐波系数。",
    "第5章": "先写幅度条件 |Aβ|≥1、相位条件 ∠Aβ=2kπ，再讨论稳幅机制。",
    "第6章": "先把信号写成“载波×包络”，再看边带和功率分配。",
    "第7章": "先写混频产物 fLO±fs，再做中频与镜像判别。",
    "第8章": "先区分 AM/FM/PM 谁在变，再带入 Δf、mf、Carson 带宽。",
}

DIMENSION_RULES: list[str] = [
    "效率、增益系数、调制度、调频指数都应是无量纲；若算出有单位，公式链必有漏项。",
    "功率单位是W，电压平方除电阻可得到功率：P=U^2/R，是最常用的反查式。",
    "频率f单位Hz，角频率ω单位rad/s，二者关系ω=2πf，考试最常见漏2π。",
    "带宽B统一用Hz；写到“kHz/MHz”时必须和题目统一量级。",
]

FORMULA_SHEET: dict[str, list[tuple[str, str, str]]] = {
    "第4章": [
        ("ηc = Po / Pdc", "效率定义，0<ηc<1", "无量纲"),
        ("Pdc = VCC · IC0", "直流输入功率", "W"),
        ("Po = Vcm² / (2Rp) = (1/2)VcmIcm1", "谐振功放基波输出功率", "W"),
        ("Pc = Pdc - Po", "管耗功率（热）", "W"),
    ],
    "第5章": [
        ("|Aβ| ≥ 1（起振），|Aβ| = 1（稳振）", "振荡幅度条件", "无量纲"),
        ("∠Aβ = 2kπ", "振荡相位条件", "rad"),
        ("f0 ≈ 1/(2π√LC)", "LC选频近似频率", "Hz"),
    ],
    "第6章": [
        ("cosω1t·cosω2t = 0.5[cos(ω1−ω2)t + cos(ω1+ω2)t]", "和差频展开核心", "—"),
        ("ωIF = |ωs − ωL| 或 ωs + ωL", "搬移后频率位置", "rad/s"),
    ],
    "第7章": [
        ("ma = (Vmax − Vmin)/(Vmax + Vmin)", "AM调制度", "无量纲"),
        ("BAM = 2fm,max", "AM带宽", "Hz"),
        ("Gmix = PI / PS（或VIF / VS）", "混频增益定义", "无量纲"),
    ],
    "第8章": [
        ("mf = Δf / fm", "调频指数", "无量纲"),
        ("BCarson ≈ 2(Δf + fm,max)", "Carson带宽估算", "Hz"),
        ("kf = Δf / Vm", "调频灵敏度（近似线性区）", "Hz/V"),
    ],
}

MOTHER_PATTERNS: list[tuple[str, str, str, str, str]] = [
    (
        "第4章",
        "丙类谐振功放效率/负载计算",
        "判工作状态→写导通角与分解系数→算基波电流/电压→算Po、Pdc、η",
        "忘记先判状态；把峰值和有效值混用；效率算出>1",
        "效率必无量纲且<1，Po 与 Pdc 同单位W",
    ),
    (
        "第5章",
        "振荡起振与稳振条件判断",
        "写环路增益Aβ→幅度条件|Aβ|≥1→相位条件∠Aβ=2kπ→说明稳幅机制",
        "只写幅度不写相位；把起振条件当稳态条件",
        "起振看“能不能长起来”，稳振看“最后是否回到1”",
    ),
    (
        "第6章",
        "AM/DSB/SSB 边带与功率分配",
        "先写时域表达式→频域列载波与边带→按系数算边带功率与总功率",
        "边带频率写错号；双边带宽写成fm而不是2fm",
        "乘法在频域就是“平移复制”，左右边带天然成对",
    ),
    (
        "第7章",
        "混频与镜像频率判别",
        "列出fLO±fs→锁定中频fIF→反推镜像频率fimg→讨论前端滤波要求",
        "只算中频不查镜像；高/低侧注入混淆",
        "混频器只会“加减频”，不会凭空创造新机制",
    ),
    (
        "第8章",
        "FM/PM 指数与带宽估算",
        "先辨认是FM还是PM→求Δf与mf(或βp)→用Carson公式估算带宽",
        "把Δf和fm混淆；公式里漏掉2倍因子",
        "指数越大，频谱越宽；这是能量分散到更多边带的结果",
    ),
]

REVIEW_FOCUS_FILE = Path("extracted/2026通信电子线路总复习.txt")

CHAPTER_FOCUS_FALLBACK: dict[str, list[str]] = {
    "第4章": [
        "谐振功放指标与三种工作状态判别（欠压/临界/过压）。",
        "功率、效率、谐振电阻计算（已知分解系数时快速代入）。",
        "折线法：输入/转移/输出特性曲线。",
        "负载特性、调制特性、放大特性与L/π匹配原理。",
    ],
    "第5章": [
        "三端式与晶体振荡器：起振、平衡、稳定条件。",
        "相位判据与组成法则，振荡频率求解。",
        "提高频率稳定度：克拉泼、西勒等结构。",
    ],
    "第6章": [
        "线性时变分析法的建模步骤。",
        "单二极管与平衡电路的频谱线搬移规律。",
    ],
    "第7章": [
        "AM表达式、频谱、带宽与普通AM/DSB概念。",
        "包络检波失真类型与判别。",
        "混频增益计算与混频失真。",
    ],
    "第8章": [
        "FM表达式、调制灵敏度、调频指数、最大频偏与带宽。",
        "直接/间接调频实现思路。",
        "鉴频特性、鉴频跨导、鉴频带宽与电路类型。",
    ],
}

CH123_FALLBACK: dict[str, list[str]] = {
    "第1章": [
        "无线电通信基本概念、频段划分与高频特点。",
        "发射与接收系统方框图、调制与解调基本关系。",
        "本课程中非线性电路的角色与典型任务。",
    ],
    "第2章": [
        "串并联转换与谐振条件。",
        "串联/并联谐振回路幅频、相频、阻抗特性。",
        "通频带与接入系数的计算与物理意义。",
    ],
    "第3章": [
        "晶体管高频小信号等效模型与通路分析。",
        "单调谐谐振放大器增益、Q值与通频带。",
        "稳定措施：中和法、失配法的适用场景。",
    ],
}

PPT_TEXT_FILES: dict[str, list[Path]] = {
    "第4章": [Path("extracted/4谐振功率放大器_ppt_raw_extract.txt")],
    "第5章": [Path("extracted/5正弦波振荡器_ppt_raw_extract.txt")],
    "第6章": [Path("extracted/6.频谱线性搬移电路_ppt_raw_extract.txt")],
    "第7章": [Path("extracted/7频谱线性搬移电路V10_pptx.txt")],
    "第8章": [
        Path("extracted/8.1调角波的基本特征_pptx.txt"),
        Path("extracted/8.2.1调频电路-直接调频与间接调频_pptx.txt"),
        Path("extracted/8.2.2调频电路-变容二极管直接调频电路_pptx.txt"),
        Path("extracted/8.3.1调频波的解调-限幅鉴频方法概述_pptx.txt"),
        Path("extracted/8.3.2调频波的解调-斜率鉴频与叠加型相位鉴频器_pptx.txt"),
        Path("extracted/8.4.1调频波的解调-比例鉴频器_pptx.txt"),
        Path("extracted/8.4.2调频波的解调-乘积型鉴频器_pptx.txt"),
    ],
}

EXTERNAL_METHODS: list[tuple[str, str, str]] = [
    (
        "检索练习（Testing Effect）",
        "每做完一组题，不看答案先闭卷复述“定义-公式链-边界条件”，再核对。",
        "https://journals.sagepub.com/doi/10.1111/j.1467-9280.2006.01693.x",
    ),
    (
        "间隔复现（Spaced Practice）",
        "同一母题不要连刷到底，间隔后回做，优先检测是否还能独立推出关键公式。",
        "https://pubmed.ncbi.nlm.nih.gov/16719566/",
    ),
    (
        "高效学习技术分级（High-Utility Techniques）",
        "优先用练习测试+分散练习，少用纯重读；每题至少写一次“为什么”。",
        "https://journals.sagepub.com/doi/10.1177/1529100612453266",
    ),
    (
        "间隔+测试组合增益",
        "把小测嵌入间隔复习，先测后看解析，强化长期保持与迁移。",
        "https://journals.sagepub.com/doi/abs/10.1177/2372732215624708",
    ),
]

CHAPTER_IMAGE_CANDIDATES: list[tuple[str, Path, str]] = [
    ("第4章", Path("extracted/ch4_redo_assets/source_fig_4_3_10_load_characteristics.png"), "第4章 负载特性经典图（原题解截图）"),
    ("第5章", Path("extracted/ch5_redo_assets/source_fig_5_5_2_loop_model.png"), "第5章 振荡环路模型经典图（原题解截图）"),
    ("第6章", Path("extracted/ch6_redo_assets/source_fig_7_15_diode_balance.png"), "第6章 平衡电路/频谱搬移经典图（原题解截图）"),
    ("第7章", Path("extracted/ch7_redo_assets/source_fig_7_3_spectrum.png"), "第7章 调幅频谱经典图（原题解截图）"),
    ("第8章", Path("extracted/ch8_redo_assets/source_exam_pll_block.png"), "第8章 PLL与鉴频相关框图（原题解截图）"),
]

CH4_BIG_EXAMPLES: list[tuple[str, list[str], list[str], str, str]] = [
    (
        "母题A：已知VCC、IC0、Po，求ηc、Rp、Icm1与导通角判定",
        [
            "已知：VCC、IC0、Po，常见还给电压利用系数ξ。",
            "目标：ηc、Rp、Icm1，并据g1=Icm1/IC0反查导通角θc。",
        ],
        [
            "1) 直流功率：Pdc = VCC·IC0。",
            "2) 效率：ηc = Po / Pdc（先验检查：0<ηc<1）。",
            "3) 若已知ξ，先得Vcm=ξVCC；再由Po=Vcm²/(2Rp)求Rp。",
            "4) 基波电流峰值：Icm1 = 2Po / Vcm。",
            "5) 计算g1(θc)=Icm1/IC0，结合表或图判θc与工作状态。",
        ],
        "峰值/有效值混用最常见；另一个高频错误是把Po写成Vcm²/Rp而漏掉1/2。",
        "先从能量守恒看：Pdc=Po+Pc，效率提升本质是把耗散Pc压低。",
    ),
    (
        "母题B：负载变化下欠压/临界/过压状态与输出变化",
        [
            "已知：负载等效电阻Rp变化或外接匹配网络参数变化。",
            "目标：判断状态迁移、分析Po、ηc、IC0趋势。",
        ],
        [
            "1) 先在特性图上定位当前静态工作点（不要先算到底）。",
            "2) 判断Rp增减导致集电极电压摆幅与电流脉冲的变化方向。",
            "3) 比较是否跨过临界边界，判欠压/临界/过压区。",
            "4) 用Po≈V1I1/2与Pdc=VCCIC0讨论效率与耗散变化。",
            "5) 最后回到PPT定义句：‘某区线性好/效率高/失真风险’收口。",
        ],
        "只算数值不先判区间，结论经常反号；另外忽略谐振回路储能会误判电压相位关系。",
        "把谐振回路看成“只放行目标频率的能量闸门”，负载变化是在改闸门开度。",
    ),
]

CHAPTER_BIG_EXAMPLES: dict[str, list[tuple[str, list[str], list[str], str, str]]] = {
    "第4章": CH4_BIG_EXAMPLES,
    "第5章": [
        (
            "母题5-A：振荡三条件 + 同同反判据",
            ["已知：电路拓扑与支路感容性质。", "目标：判断能否起振并写出条件。"],
            ["1) 相位条件：∠T=2kπ。", "2) 幅度条件：起振|T|>1、稳态|T|=1。", "3) 三点式组成：两同一异。"],
            "把|T|>1当稳态条件；同同反判据写反。",
            "先判相位再判幅度，别一上来代数值。",
        ),
        (
            "母题5-B：晶体等效与可振区",
            ["已知：频点与晶体参数关系。", "目标：判断晶体等效性质与可振性。"],
            ["1) 先判频点落在串/并联谐振哪一侧。", "2) 写等效阻抗性质（感/容/近似短路）。", "3) 联立三条件判可振。"],
            "忽略频点相对位置；等效结论与相位判据冲突。",
            "把晶体看成“随频率变号的电抗”，先定区间再下结论。",
        ),
    ],
    "第6章": [
        (
            "母题6-A：乘法生和差频（线性时变）",
            ["已知：输入信号与本振信号表达式。", "目标：输出关键频率分量与保留项。"],
            ["1) 写核心：u_o∝u_s·g(t)。", "2) 用三角恒等式展开。", "3) 读出ωs±ωL。", "4) 结合滤波器保留目标分量。"],
            "只写结果不写乘法来源；忽略滤波器作用。",
            "混频本质是“频谱平移”，先乘再滤就不会乱。",
        ),
        (
            "母题6-B：平衡混频器优势分析",
            ["已知：单端/平衡拓扑。", "目标：比较泄漏、杂散、隔离度优势。"],
            ["1) 先讲对称性相消。", "2) 再讲本振泄漏与偶次项抑制。", "3) 落到系统指标（隔离度/动态范围）。"],
            "只说“增益更大”但不讲抑制机制。",
            "结构决定频谱，平衡的价值是“减法”不是“加法”。",
        ),
    ],
    "第7章": [
        (
            "母题7-A：AM频谱与调制度",
            ["已知：Vmax、Vmin或AM表达式。", "目标：求ma、频谱与带宽。"],
            ["1) ma=(Vmax−Vmin)/(Vmax+Vmin)。", "2) 普通AM：载波+上下边带。", "3) 带宽BW=2fm。"],
            "把DSB-SC当普通AM；ma分子分母写反。",
            "先看包络再写频谱，图像直觉会帮你避坑。",
        ),
        (
            "母题7-B：检波/同步检波失真判断",
            ["已知：检波拓扑或同步条件。", "目标：判断是否可恢复及失真类型。"],
            ["1) 包络检波：整流+RC平滑+放电。", "2) 同步检波关键：同频同相。", "3) 频偏会引入差拍失真。"],
            "只记结论不写条件；漏写相位同步要求。",
            "检波是“逆调制”，输入条件不满足就会失真。",
        ),
    ],
    "第8章": [
        (
            "母题8-A：FM/PM表达式与参数变化",
            ["已知：角调表达式或倍频/混频链路。", "目标：求Δf、mf及参数变化规律。"],
            ["1) FM看Δω(t)，PM看Δφ(t)。", "2) 间接调频=积分后调相。", "3) 倍频后fc与Δf同比增大，Ω不变，mf增大。"],
            "把Ω也按倍频放大；FM/PM变量混淆。",
            "先分“谁在变”，再谈公式，角调题会稳很多。",
        ),
        (
            "母题8-B：鉴频线性范围与PLL应用",
            ["已知：鉴频特性曲线或锁相框图。", "目标：判断失真风险与控制对象。"],
            ["1) 鉴频线性范围应覆盖最大频偏。", "2) AFC控频、AGC控幅、PLL控相。", "3) PLL+分频可做频率合成。"],
            "AFC/AGC混写；只写“可用”不写依据。",
            "鉴频看线性，PLL看锁定，两条线索别混在一起。",
        ),
    ],
}


def x(text: object) -> str:
    return escape(str(text), {'"': "&quot;"})


def r(text: str, bold: bool = False, color: str | None = None, size: int | None = None) -> str:
    east = "Microsoft YaHei"
    ascii_font = "Arial"
    props = [f'<w:rFonts w:ascii="{ascii_font}" w:eastAsia="{east}" w:hAnsi="{ascii_font}"/>']
    if bold:
        props.append("<w:b/>")
    if color:
        props.append(f'<w:color w:val="{color}"/>')
    if size:
        props.append(f'<w:sz w:val="{size}"/>')
    return "<w:r><w:rPr>" + "".join(props) + f'</w:rPr><w:t xml:space="preserve">{x(text)}</w:t></w:r>'


def p(text: str = "", style: str | None = None, bold: bool = False, color: str | None = None) -> str:
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    return f"<w:p>{ppr}{r(text, bold=bold, color=color)}</w:p>"


def p_runs(runs: list[str], style: str | None = None, align: str | None = None) -> str:
    ppr_parts = []
    if style:
        ppr_parts.append(f'<w:pStyle w:val="{style}"/>')
    if align:
        ppr_parts.append(f'<w:jc w:val="{align}"/>')
    ppr = "<w:pPr>" + "".join(ppr_parts) + "</w:pPr>" if ppr_parts else ""
    return f"<w:p>{ppr}{''.join(runs)}</w:p>"


def keep_next_heading(text: str, level: int = 1) -> str:
    style = "Heading1" if level == 1 else "Heading2"
    return p(text, style)


def caption(text: str) -> str:
    return p(text, "Caption")


def numbered(items: list[str]) -> str:
    return "".join(p(f"{i}. {item}", "ListText") for i, item in enumerate(items, 1))


def table(rows: list[list[str]], widths: list[int] | None = None) -> str:
    cols = len(rows[0])
    if widths is None:
        widths = [CONTENT_W // cols] * cols
    borders = "".join([
        '<w:top w:val="single" w:sz="4" w:color="D2DAE2"/>',
        '<w:left w:val="single" w:sz="4" w:color="D2DAE2"/>',
        '<w:bottom w:val="single" w:sz="4" w:color="D2DAE2"/>',
        '<w:right w:val="single" w:sz="4" w:color="D2DAE2"/>',
    ])
    out = [f'<w:tbl><w:tblPr><w:tblW w:w="{CONTENT_W}" w:type="dxa"/></w:tblPr><w:tblGrid>']
    for w in widths:
        out.append(f'<w:gridCol w:w="{w}"/>')
    out.append("</w:tblGrid>")
    for i, row in enumerate(rows):
        out.append("<w:tr>")
        for j, cell in enumerate(row):
            fill = "EAF2F8" if i == 0 else ("FBFCFE" if i % 2 == 0 else "FFFFFF")
            out.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{widths[j]}" w:type="dxa"/>'
                f'<w:shd w:fill="{fill}"/><w:tcBorders>{borders}</w:tcBorders>'
                '<w:tcMar><w:top w:w="90" w:type="dxa"/><w:left w:w="110" w:type="dxa"/>'
                '<w:bottom w:w="90" w:type="dxa"/><w:right w:w="110" w:type="dxa"/></w:tcMar></w:tcPr>'
                + p(cell, bold=(i == 0))
                + "</w:tc>"
            )
        out.append("</w:tr>")
    out.append("</w:tbl>")
    return "".join(out)


def callout(title: str, body: str, fill: str = "F6F9FC", border: str = "9DB2C5") -> str:
    cell = (
        f'<w:tc><w:tcPr><w:tcW w:w="{CONTENT_W}" w:type="dxa"/>'
        f'<w:shd w:fill="{fill}"/><w:tcBorders>'
        f'<w:top w:val="single" w:sz="8" w:color="{border}"/>'
        f'<w:left w:val="single" w:sz="8" w:color="{border}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:color="{border}"/>'
        f'<w:right w:val="single" w:sz="8" w:color="{border}"/></w:tcBorders>'
        '<w:tcMar><w:top w:w="150" w:type="dxa"/><w:left w:w="180" w:type="dxa"/>'
        '<w:bottom w:w="150" w:type="dxa"/><w:right w:w="180" w:type="dxa"/></w:tcMar></w:tcPr>'
        + p_runs([r(title + "：", bold=True, color="1F4E79"), r(body)])
        + "</w:tc>"
    )
    return f'<w:tbl><w:tblPr><w:tblW w:w="{CONTENT_W}" w:type="dxa"/></w:tblPr><w:tr>{cell}</w:tr></w:tbl>'


def image_para(rid: str, path: Path, width_in: float = 5.8, caption_text: str | None = None) -> str:
    im = Image.open(path)
    ratio = im.height / max(im.width, 1)
    cx = int(width_in * EMU_PER_INCH)
    cy = int(width_in * ratio * EMU_PER_INCH)
    xml = f'''
<w:p>
  <w:pPr><w:jc w:val="center"/></w:pPr>
  <w:r>
    <w:drawing>
      <wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" distT="0" distB="0" distL="0" distR="0">
        <wp:extent cx="{cx}" cy="{cy}"/>
        <wp:docPr id="{rid.replace("rIdImg", "")}" name="{x(path.name)}"/>
        <a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
          <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
            <pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
              <pic:nvPicPr><pic:cNvPr id="0" name="{x(path.name)}"/><pic:cNvPicPr/></pic:nvPicPr>
              <pic:blipFill><a:blip xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
              <pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>
            </pic:pic>
          </a:graphicData>
        </a:graphic>
      </wp:inline>
    </w:drawing>
  </w:r>
</w:p>'''
    if caption_text:
        xml += caption(caption_text)
    return xml


def collect_chapter_images() -> list[tuple[str, Path, str]]:
    return [(ch, p, cap) for ch, p, cap in CHAPTER_IMAGE_CANDIDATES if p.exists()]


def chapter_var_table(chapter: str) -> str:
    rows = [["符号", "定义", "单位/量纲", "物理直觉"]]
    for symbol, definition, unit, intuition in CHAPTER_VAR_GLOSSARY.get(chapter, []):
        rows.append([symbol, definition, unit, intuition])
    return table(rows, [1100, 2000, 1400, 5006])


def dimension_check_tip(stem: str, answer: str) -> str:
    text = f"{stem} {answer}"
    tips: list[str] = []
    if ("效率" in text) or ("η" in text):
        tips.append("效率应为无量纲，数值通常在0~1（或0%~100%）之间。")
    if ("功率" in text) or ("P" in text):
        tips.append("功率结果单位应为W，可用 P=U^2/R 或 P=IU 反查。")
    if ("频率" in text) or ("带宽" in text) or ("谐振" in text) or ("f" in text):
        tips.append("频率/带宽单位是Hz；角频率要额外乘2π。")
    if ("电压" in text) or ("V" in text):
        tips.append("电压单位是V，注意峰值/有效值是否已换算。")
    if not tips:
        tips.append("先检查单位是否自洽，再检查数量级是否符合电路常识。")
    return "；".join(tips[:2])


def solve_skeleton(chapter: str, qtype: str, stem: str) -> str:
    if qtype == "fill":
        prefix = "填空题先做“定义-单位-数量级”三连检。"
    elif qtype == "choice":
        prefix = "选择题先排错（量纲/极限/方向），再代公式。"
    else:
        prefix = "判断题先找反例或边界条件，再回归定义。"

    if chapter == "第4章":
        core = "先判工作状态，再写Po、Pdc、η链条。"
    elif chapter == "第5章":
        core = "先写环路增益Aβ，再判幅度与相位条件。"
    elif chapter == "第6章":
        core = "先分载波与调制，再在频域看平移与边带。"
    elif chapter == "第7章":
        core = "先列频谱位置，再判断检波/混频条件。"
    else:
        core = "先判是FM还是PM，再求指数与带宽。"

    extra = "若结果和常识冲突（如效率>1、带宽为负），立即回查峰值/有效值和2π。"
    return f"{prefix}{core}{extra}"


def load_focus_points() -> dict[str, list[str]]:
    if not REVIEW_FOCUS_FILE.exists():
        return CHAPTER_FOCUS_FALLBACK
    text = REVIEW_FOCUS_FILE.read_text(encoding="utf-8", errors="ignore")
    out = {k: [] for k in CHAPTER_FOCUS_FALLBACK}
    chapter_pattern = re.compile(r"第\s*([4-8])\s*章[^\n]*\n(.*?)(?=\n第\s*[1-9]\s*章|\Z)", re.S)
    for m in chapter_pattern.finditer(text):
        chapter = f"第{m.group(1)}章"
        block = m.group(2)
        lines = []
        for ln in block.splitlines():
            s = ln.strip().strip("⚫").strip("•").strip("-").strip()
            if not s:
                continue
            if s.startswith("习题"):
                continue
            if len(s) < 6:
                continue
            lines.append(s)
        dedup: list[str] = []
        for s in lines:
            if s not in dedup:
                dedup.append(s)
        if dedup:
            out[chapter] = dedup[:6]
    for k, v in CHAPTER_FOCUS_FALLBACK.items():
        if not out.get(k):
            out[k] = v
    return out


def load_ch123_focus() -> dict[str, list[str]]:
    out = {k: [] for k in CH123_FALLBACK}
    if not REVIEW_FOCUS_FILE.exists():
        return CH123_FALLBACK
    text = REVIEW_FOCUS_FILE.read_text(encoding="utf-8", errors="ignore")
    chapter_pattern = re.compile(r"第\s*([1-3])\s*章[^\n]*\n(.*?)(?=\n第\s*[1-9]\s*章|\Z)", re.S)
    for m in chapter_pattern.finditer(text):
        chapter = f"第{m.group(1)}章"
        block = m.group(2)
        lines = []
        for ln in block.splitlines():
            s = ln.strip().strip("⚫").strip("•").strip("-").strip()
            if not s:
                continue
            if s.startswith("习题"):
                continue
            if len(s) < 6:
                continue
            lines.append(s)
        dedup: list[str] = []
        for s in lines:
            if s not in dedup:
                dedup.append(s)
        if dedup:
            out[chapter] = dedup[:6]
    for k, v in CH123_FALLBACK.items():
        if not out.get(k):
            out[k] = v
    return out


def useful_ppt_lines(text: str) -> list[str]:
    lines: list[str] = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s:
            continue
        if s.startswith("===") or s.lower().startswith("slide"):
            continue
        if "http://" in s or "https://" in s or "xmlns" in s:
            continue
        if len(s) < 6 or len(s) > 70:
            continue
        zh = len(re.findall(r"[\u4e00-\u9fff]", s))
        if zh < 4:
            continue
        # 避免过多标题重复
        if "高频（通信）电子线路" in s or "武汉大学电子信息学院" in s:
            continue
        lines.append(s)
    dedup: list[str] = []
    for s in lines:
        if s not in dedup:
            dedup.append(s)
    return dedup


def load_ppt_anchors(focus_points: dict[str, list[str]]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for ch, files in PPT_TEXT_FILES.items():
        collected: list[str] = []
        for fp in files:
            if fp.exists():
                txt = fp.read_text(encoding="utf-8", errors="ignore")
                collected.extend(useful_ppt_lines(txt))
        # 4/5/6 的原始ppt文本抽取质量可能较低，回退到课程重点语句
        if len(collected) < 3:
            out[ch] = [f"（提取回退）{x}" for x in focus_points.get(ch, CHAPTER_FOCUS_FALLBACK[ch][:4])]
        else:
            out[ch] = collected[:8]
    return out


Card = tuple[str, str, str, str, str, str, str]


def extract_card_lists(script_path: Path) -> dict[str, list[Card]]:
    out: dict[str, list[Card]] = {"fill": [], "choice": [], "judge": []}
    if not script_path.exists():
        return out
    src = script_path.read_text(encoding="utf-8-sig")
    tree = ast.parse(src)
    name_map = {"fill_cards": "fill", "choice_cards": "choice", "judge_cards": "judge"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            var_name = node.targets[0].id
            if var_name not in name_map:
                continue
            try:
                raw = ast.literal_eval(node.value)
            except Exception:
                continue
            cards: list[Card] = []
            for item in raw:
                if isinstance(item, tuple) and len(item) == 7:
                    cards.append(tuple(str(x) for x in item))  # type: ignore[arg-type]
            out[name_map[var_name]] = cards
    return out


def load_cards() -> list[tuple[str, str, Card]]:
    chapter_scripts = [
        ("第4章", Path("py_scripts/make_ch4_review_docx.py")),
        ("第5章", Path("py_scripts/make_ch5_review_docx.py")),
        ("第6章", Path("py_scripts/make_ch6_review_docx.py")),
        ("第7章", Path("py_scripts/make_ch7_review_docx.py")),
        ("第8章", Path("py_scripts/make_ch8_review_docx.py")),
    ]
    out: list[tuple[str, str, Card]] = []
    for chapter, script in chapter_scripts:
        data = extract_card_lists(script)
        for t in ("fill", "choice", "judge"):
            for card in data[t]:
                out.append((chapter, t, card))
    return out


def qa_block(chapter: str, qtype: str, card: Card, idx: int) -> str:
    tag, stem, answer, intuition, high_view, ppt_anchor, source = card
    type_cn = {"fill": "填空", "choice": "选择", "judge": "判断"}[qtype]
    parts: list[str] = []
    parts.append(p_runs([r(f"{chapter}-{type_cn}-{idx}", bold=True, color="1F4E79"), r(f" ｜{tag} ｜{source}", color="5E6D7A")], "QAHeader"))
    parts.append(p_runs([r("题干：", bold=True, color="355D7A"), r(stem)], "QABody"))
    parts.append(p_runs([r("答案：", bold=True, color="1D6F2E"), r(answer, bold=True, color="1D6F2E")], "QABody"))
    parts.append(p_runs([r("变量提醒：", bold=True, color="355D7A"), r(CHAPTER_VAR_HINTS.get(chapter, "先定义变量，再下公式。"))], "QABody"))
    parts.append(p_runs([r("量纲快检：", bold=True, color="355D7A"), r(dimension_check_tip(stem, answer))], "QABody"))
    parts.append(p_runs([r("解题骨架：", bold=True, color="355D7A"), r(solve_skeleton(chapter, qtype, stem))], "QABody"))
    parts.append(p_runs([r("物理直觉：", bold=True, color="355D7A"), r(intuition)], "QABody"))
    parts.append(p_runs([r("高观点：", bold=True, color="355D7A"), r(high_view)], "QABody"))
    parts.append(p_runs([r("PPT落点：", bold=True, color="7A5B1F"), r(ppt_anchor)], "QABody"))
    return "".join(parts)


def build_doc() -> tuple[str, dict[str, Path]]:
    all_cards = load_cards()
    focus_points = load_focus_points()
    ch123_focus = load_ch123_focus()
    ppt_anchors = load_ppt_anchors(focus_points)
    chapter_images = collect_chapter_images()
    img_map = {f"rIdImg{i}": path for i, (_, path, _) in enumerate(chapter_images, 1)}
    rid_for = {path.resolve(): rid for rid, path in img_map.items()}
    chapter_order = ["第4章", "第5章", "第6章", "第7章", "第8章"]
    by_chapter: dict[str, list[tuple[str, Card]]] = {ch: [] for ch in chapter_order}
    for ch, t, c in all_cards:
        by_chapter[ch].append((t, c))
    source_map: dict[str, list[str]] = {}
    for ch in chapter_order:
        srcs = sorted({card[6] for _, card in by_chapter[ch]})
        source_map[ch] = srcs
    all_index_rows: list[list[str]] = []

    parts: list[str] = []
    parts.append(p("高频电子线路 一体化总复习一册", "Title"))
    parts.append(p("第4-8章｜考点+母题+真题同构+非大题解析（单文档版）", "Subtitle"))
    parts.append(
        callout(
            "说明",
            "你要求减少文件数量，这一册把单元复习合并到一个文档。建议把它设为唯一主文档。",
            "FFF7E8",
            "E2B45F",
        )
    )

    total = len(all_cards)
    parts.append(keep_next_heading("一、覆盖概览"))
    rows = [["章节", "题卡数", "核心母题", "首要动作"]]
    core = {
        "第4章": ("13", "4-10/4-11/4-16/4-19/4-30", "先判状态"),
        "第5章": ("15", "5-3/5-5/5-10/5-15/5-22", "先判相位"),
        "第6章": ("14", "6-7/6-9", "先找乘积项"),
        "第7章": ("16", "7-2/7-5/7-12/7-19/7-27/7-28", "先写频谱"),
        "第8章": ("17", "8.1/8.2/8.3/8.4/PLL", "先分被调变量"),
    }
    for ch in chapter_order:
        n = str(len(by_chapter[ch]))
        rows.append([ch, n, core[ch][1], core[ch][2]])
    rows.append(["合计", str(total), "4-8章", "按章节闭环刷题"])
    parts.append(table(rows, [1200, 1000, 4300, 2526]))

    parts.append(keep_next_heading("第4章先手训练（按你当前进度）", 2))
    ch4_cards = by_chapter["第4章"]
    parts.append(
        callout(
            "先手原则",
            "你现在从第4章开始：先做状态判别（4-11）→功率效率链（4-10/4-30）→调幅与匹配（4-16/4-19）。每题先写变量定义和单位，再写公式链。",
            "EEF8FF",
            "7EA9CF",
        )
    )
    rows_ch4 = [["优先级", "第4章动作", "输出检查"]]
    rows_ch4.append(["1", "先刷第4章全部填空与判断（概念+趋势）", "能口述欠压/临界/过压判据"])
    rows_ch4.append(["2", "再刷第4章选择题（公式与量纲）", "η、Po、Pdc、Rp关系不混淆"])
    rows_ch4.append(["3", "最后做第4章大题母题A/B", "步骤链完整且有物理解释"])
    parts.append(table(rows_ch4, [900, 4800, 3026]))
    preview_rows = [["第4章题卡预览", "来源"]]
    for i, (_, card) in enumerate(ch4_cards[:6], 1):
        preview_rows.append([f"{i}. {card[0]}：{card[1][:36]}...", card[6]])
    parts.append(table(preview_rows, [5600, 3126]))
    parts.append(keep_next_heading("第4章闭卷自测10题（先做后看答案）", 2))
    test_rows = [["题号", "自测题（来自往年题/母题同构）"]]
    for i, (_, card) in enumerate(ch4_cards[:10], 1):
        test_rows.append([str(i), f"{card[1]}"])
    parts.append(table(test_rows, [700, 8026]))
    ans_rows = [["题号", "参考答案", "快速检验点"]]
    for i, (_, card) in enumerate(ch4_cards[:10], 1):
        ans_rows.append([str(i), card[2], dimension_check_tip(card[1], card[2])])
    parts.append(table(ans_rows, [700, 2400, 5626]))

    parts.append(keep_next_heading("第5-8章闭卷自测（每章6题）", 2))
    for ch in ["第5章", "第6章", "第7章", "第8章"]:
        cards = by_chapter[ch]
        parts.append(keep_next_heading(ch, 2))
        test_rows_ch = [["题号", "自测题（先闭卷作答）"]]
        for i, (_, card) in enumerate(cards[:6], 1):
            test_rows_ch.append([str(i), card[1]])
        parts.append(table(test_rows_ch, [700, 8026]))
        ans_rows_ch = [["题号", "参考答案", "快速检验点"]]
        for i, (_, card) in enumerate(cards[:6], 1):
            ans_rows_ch.append([str(i), card[2], dimension_check_tip(card[1], card[2])])
        parts.append(table(ans_rows_ch, [700, 2400, 5626]))

    parts.append(keep_next_heading("真题非大题覆盖清单（防漏题）", 2))
    rows_cov = [["章节", "题卡数", "去重来源数", "来源样例"]]
    for ch in chapter_order:
        srcs = source_map[ch]
        sample = "；".join(srcs[:3]) + ("；..." if len(srcs) > 3 else "")
        rows_cov.append([ch, str(len(by_chapter[ch])), str(len(srcs)), sample])
    parts.append(table(rows_cov, [900, 900, 1100, 7126]))
    parts.append(
        callout(
            "检查规则",
            "每章先看“去重来源数”是否>0，再看本章题卡是否全部做过；若某来源没刷到，按来源关键词回到对应题卡。",
            "FFF9EC",
            "D7B36B",
        )
    )

    parts.append(keep_next_heading("二、1-3章期末速补（总复习要求对齐）"))
    for ch in ["第1章", "第2章", "第3章"]:
        parts.append(keep_next_heading(ch, 2))
        parts.append(numbered(ch123_focus.get(ch, CH123_FALLBACK[ch])))
    parts.append(
        callout(
            "为什么要加1-3章",
            "虽然你现在从第4章开始，但期末覆盖1-8章，这里给你最小闭环的1-3章补齐提纲，避免丢基础分。",
            "FFF7ED",
            "E0B47A",
        )
    )

    parts.append(keep_next_heading("三、2026总复习重点映射（来自你的资料）"))
    for ch in chapter_order:
        parts.append(keep_next_heading(ch, 2))
        parts.append(numbered(focus_points.get(ch, CHAPTER_FOCUS_FALLBACK[ch])))
        parts.append(
            callout(
                "对接方式",
                f"先按这章重点刷本章题卡，再做母题框架题；每做完1题，用PPT定义句复述一次。",
                "F5FAFF",
                "8AAED3",
            )
        )

    parts.append(keep_next_heading("四、PPT锚点摘录（回看课件时优先定位）"))
    for ch in chapter_order:
        parts.append(keep_next_heading(ch, 2))
        parts.append(numbered(ppt_anchors.get(ch, [])))
    parts.append(
        callout(
            "使用方式",
            "先看本章锚点，再做题卡；若卡住，按锚点关键词去PPT里反查图和定义句。",
            "F7FAFF",
            "8FAFD3",
        )
    )
    parts.append(keep_next_heading("PPT经典图速记（章节关键图）", 2))
    for ch, path, cap in chapter_images:
        parts.append(keep_next_heading(ch, 2))
        rid = rid_for[path.resolve()]
        parts.append(image_para(rid, path, 5.9, cap))

    parts.append(keep_next_heading("五、零基础修补：变量定义 + 量纲直觉"))
    parts.append(
        callout(
            "怎么用这一节",
            "你基础薄弱时，不要直接背答案。先把变量定义、单位、物理意义连起来，再去做题会稳很多。",
            "EFF6FF",
            "87A9D6",
        )
    )
    for ch in chapter_order:
        parts.append(keep_next_heading(f"{ch}变量定义总表", 2))
        parts.append(chapter_var_table(ch))
    parts.append(keep_next_heading("通用量纲快检规则", 2))
    parts.append(numbered(DIMENSION_RULES))
    parts.append(keep_next_heading("跨章节核心公式总表（考前速过）", 2))
    for ch in chapter_order:
        parts.append(keep_next_heading(ch, 2))
        rows_formula = [["公式", "适用场景/说明", "单位或量纲"]]
        for formula, scene, unit in FORMULA_SHEET.get(ch, []):
            rows_formula.append([formula, scene, unit])
        parts.append(table(rows_formula, [3300, 4200, 1226]))

    parts.append(keep_next_heading("六、大题通用模板（考试可套）"))
    parts.append(
        numbered(
            [
                "先写：本题属于哪一章哪一类模型（功放/振荡/搬移/角调）。",
                "再写：已知量与所求量，符号统一。",
                "写最短公式链（3-6步，步步带单位）。",
                "结果后补一句物理解释（趋势/边界条件）。",
                "最后用PPT定义句收口拿概念分。",
            ]
        )
    )
    parts.append(
        callout(
            "四条口令",
            "第4章先判状态；第5章先判相位；第6/7章先找乘积项；第8章先分被调变量。",
            "F2F8F3",
            "8ABF8A",
        )
    )

    parts.append(keep_next_heading("七、分章大题精讲（第4-8章）"))
    for ch in chapter_order:
        parts.append(keep_next_heading(f"{ch}大题母题", 2))
        for title, knowns, steps_chain, wrongs, intuition in CHAPTER_BIG_EXAMPLES.get(ch, []):
            parts.append(p_runs([r(title, bold=True, color="1F4E79")], "QAHeader"))
            parts.append(p_runs([r("已知/目标：", bold=True, color="355D7A"), r("；".join(knowns))], "QABody"))
            parts.append(p_runs([r("标准步骤链：", bold=True, color="355D7A"), r(" ".join(steps_chain))], "QABody"))
            parts.append(p_runs([r("易错点：", bold=True, color="8A3B2E"), r(wrongs)], "QABody"))
            parts.append(p_runs([r("直觉记忆：", bold=True, color="2E5F8A"), r(intuition)], "QABody"))

    parts.append(keep_next_heading("八、常考大题母题框架（每章1类）"))
    parts.append(
        table(
            [["章节", "母题类型", "标准步骤链", "易错点", "一分钟自检"]]
            + [[ch, model, chain, wrong, check] for ch, model, chain, wrong, check in MOTHER_PATTERNS],
            [900, 1700, 2900, 2000, 1526],
        )
    )

    parts.append(keep_next_heading("九、逐章真题/同构题解析"))
    for ch in chapter_order:
        parts.append(keep_next_heading(ch, 2))
        typed = by_chapter[ch]
        rows_ch = [["题型", "数量"]]
        for t in ("fill", "choice", "judge"):
            rows_ch.append([{"fill": "填空", "choice": "选择", "judge": "判断"}[t], str(sum(1 for tt, _ in typed if tt == t))])
        parts.append(table(rows_ch, [2200, 1800]))
        i = 1
        for t, card in typed:
            parts.append(qa_block(ch, t, card, i))
            type_cn = {"fill": "填空", "choice": "选择", "judge": "判断"}[t]
            all_index_rows.append(
                [
                    ch,
                    type_cn,
                    card[0],
                    (card[1][:26] + "...") if len(card[1]) > 26 else card[1],
                    card[6],
                    card[5],
                ]
            )
            i += 1

    parts.append(keep_next_heading("十、非大题作答套路（填/选/判）"))
    parts.append(
        table(
            [
                ["题型", "推荐流程", "拿分重点", "常见失误"],
                ["填空", "先定位章节与公式，再算单位和数量级", "定义句 + 单位正确 + 结果格式", "把角频率当频率、漏2π、漏单位"],
                ["选择", "先排错（量纲/极限/方向），再精算", "先快排再精算，节省时间", "盲算到底、忽视选项量纲"],
                ["判断", "先找反例/边界，再回到定义", "会写一句“何时成立”就稳", "把特殊条件当普遍规律"],
            ],
            [1200, 2700, 2300, 2326],
        )
    )
    parts.append(
        callout(
            "非大题统一口令",
            "先定义变量，再看单位，再判数量级，最后回到PPT定义句。这个顺序能显著降低低级错误。",
            "F9F8FF",
            "A190D4",
        )
    )

    parts.append(keep_next_heading("十一、外部证据支持的应试方法（可验证）"))
    rows_method = [["方法", "怎么用于高频电子线路", "来源链接"]]
    for name, how, src in EXTERNAL_METHODS:
        rows_method.append([name, how, src])
    parts.append(table(rows_method, [1700, 4300, 2526]))

    parts.append(keep_next_heading("十二、闭环执行（每天重复）"))
    parts.append(
        table(
            [
                ["阶段", "动作", "输出"],
                ["热身", "做10道小题（本章优先）", "暴露薄弱点"],
                ["主练", "做1道大题模板题", "完整步骤链"],
                ["复盘", "把错题改写成一句规则", "可复用口令"],
                ["复测", "次日重做前日错题", "确认是否真正掌握"],
            ],
            [1500, 4700, 2826],
        )
    )
    parts.append(callout("收尾", "只保留这一个主文档也能复习完4-8章全部题卡与母题。", "F6F9FC", "9DB2C5"))
    parts.append(keep_next_heading("附录A：75题全索引（防遗漏总核对）"))
    parts.append(
        callout(
            "核对方式",
            "按章节逐行打勾。你做完一题就在“题型+标签”对应行标记，直到75行全部完成。",
            "FFF9EF",
            "D7B36B",
        )
    )
    index_header = [["章节", "题型", "标签", "题干摘要", "来源", "PPT锚点"]]
    parts.append(table(index_header + all_index_rows, [700, 700, 1450, 1850, 1900, 3426]))
    parts.append(keep_next_heading("附录B：母题掌握度打卡（并入主文档）"))
    parts.append(
        callout(
            "打卡规则",
            "每个母题至少做3轮：第1轮看答案，第2轮半闭卷，第3轮闭卷复述步骤链。三格都打勾再算掌握。",
            "F2FAF3",
            "8CBF95",
        )
    )
    check_rows = [["章节", "母题", "第1轮", "第2轮", "第3轮", "备注"]]
    for ch, model, _, _, _ in MOTHER_PATTERNS:
        check_rows.append([ch, model, "[ ]", "[ ]", "[ ]", ""])
    parts.append(table(check_rows, [900, 2900, 900, 900, 900, 3626]))
    return "".join(parts), img_map


def styles_xml() -> str:
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="Microsoft YaHei" w:hAnsi="Arial"/><w:sz w:val="22"/></w:rPr>
    <w:pPr><w:spacing w:after="110" w:line="300" w:lineRule="auto"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Title">
    <w:name w:val="Title"/><w:basedOn w:val="Normal"/>
    <w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="Microsoft YaHei" w:hAnsi="Arial"/><w:b/><w:sz w:val="42"/><w:color w:val="183A59"/></w:rPr>
    <w:pPr><w:spacing w:after="120"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Subtitle">
    <w:name w:val="Subtitle"/><w:basedOn w:val="Normal"/>
    <w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="Microsoft YaHei" w:hAnsi="Arial"/><w:sz w:val="26"/><w:color w:val="4C6473"/></w:rPr>
    <w:pPr><w:spacing w:after="260"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/><w:basedOn w:val="Normal"/>
    <w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="Microsoft YaHei" w:hAnsi="Arial"/><w:b/><w:sz w:val="30"/><w:color w:val="1F4E79"/></w:rPr>
    <w:pPr><w:keepNext/><w:spacing w:before="320" w:after="160"/><w:outlineLvl w:val="0"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/><w:basedOn w:val="Normal"/>
    <w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="Microsoft YaHei" w:hAnsi="Arial"/><w:b/><w:sz w:val="26"/><w:color w:val="315F7D"/></w:rPr>
    <w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/><w:outlineLvl w:val="1"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="ListText">
    <w:name w:val="List Text"/><w:basedOn w:val="Normal"/>
    <w:pPr><w:ind w:left="280" w:hanging="220"/><w:spacing w:after="90"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Caption">
    <w:name w:val="Caption"/><w:basedOn w:val="Normal"/>
    <w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="Microsoft YaHei" w:hAnsi="Arial"/><w:sz w:val="20"/><w:color w:val="5F6F7F"/></w:rPr>
    <w:pPr><w:jc w:val="center"/><w:spacing w:after="140"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="QAHeader">
    <w:name w:val="QA Header"/><w:basedOn w:val="Normal"/>
    <w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="Microsoft YaHei" w:hAnsi="Arial"/><w:b/><w:sz w:val="24"/></w:rPr>
    <w:pPr><w:keepNext/><w:spacing w:before="180" w:after="40"/><w:pBdr>
      <w:top w:val="single" w:sz="8" w:color="BFD2E2"/>
      <w:left w:val="single" w:sz="8" w:color="BFD2E2"/>
      <w:right w:val="single" w:sz="8" w:color="BFD2E2"/>
    </w:pBdr><w:shd w:fill="F7FAFD"/><w:ind w:left="120" w:right="120"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="QABody">
    <w:name w:val="QA Body"/><w:basedOn w:val="Normal"/>
    <w:pPr><w:spacing w:after="40"/><w:pBdr>
      <w:left w:val="single" w:sz="8" w:color="BFD2E2"/>
      <w:right w:val="single" w:sz="8" w:color="BFD2E2"/>
      <w:bottom w:val="single" w:sz="8" w:color="BFD2E2"/>
    </w:pBdr><w:shd w:fill="F7FAFD"/><w:ind w:left="120" w:right="120"/></w:pPr>
  </w:style>
</w:styles>'''


def output_path(version: int) -> Path:
    return Path(f"{OUT_BASENAME}_v{version}.docx")


def quality_audit(body: str, all_cards_count: int, image_count: int) -> list[str]:
    checks: list[tuple[str, bool, str]] = []
    checks.append(("覆盖章节4-8", all(s in body for s in ["第4章", "第5章", "第6章", "第7章", "第8章"]), "章节标题完整"))
    checks.append(("包含1-3章速补", all(s in body for s in ["第1章", "第2章", "第3章"]), "基础章节补齐"))
    checks.append(("包含2026重点映射", "2026总复习重点映射" in body, "年度重点映射节存在"))
    checks.append(("包含第4章先手训练", "第4章先手训练" in body, "当前复习进度入口已加入"))
    checks.append(("包含第4章闭卷自测", "第4章闭卷自测10题" in body, "即时自测题已加入"))
    checks.append(("包含第5-8章闭卷自测", "第5-8章闭卷自测（每章6题）" in body, "后续章节即时自测已加入"))
    checks.append(("包含非大题覆盖清单", "真题非大题覆盖清单" in body, "来源覆盖检查已加入"))
    checks.append(("包含75题全索引", "附录A：75题全索引" in body, "全量核对附录已加入"))
    checks.append(("包含母题打卡附录", "附录B：母题掌握度打卡" in body, "掌握追踪并入主文档"))
    checks.append(("包含第4-8章大题精讲", "分章大题精讲（第4-8章）" in body, "大题步骤已扩展到4-8章"))
    checks.append(("包含PPT锚点摘录", "PPT锚点摘录" in body, "课件锚点节存在"))
    checks.append(("包含PPT经典图", image_count > 0 and "PPT经典图速记" in body, f"已插入图片数={image_count}"))
    checks.append(("包含非大题解析字段", all(s in body for s in ["题干：", "答案：", "物理直觉：", "高观点：", "PPT落点："]), "解析字段完整"))
    checks.append(("包含解题骨架字段", "解题骨架：" in body, "每题有步骤骨架提示"))
    checks.append(("包含变量定义与量纲", all(s in body for s in ["变量定义总表", "量纲快检"]), "基础修补内容已加入"))
    checks.append(("包含跨章节公式总表", "跨章节核心公式总表" in body, "高频公式速查已加入"))
    checks.append(("包含外部应试方法节", "外部证据支持的应试方法" in body, "方法论+来源已加入"))
    checks.append(("题卡数量足够", body.count("题干：") == all_cards_count, f"题干条数={body.count('题干：')}"))
    report: list[str] = []
    for name, ok, detail in checks:
        report.append(f"{'PASS' if ok else 'FAIL'} | {name} | {detail}")
    return report


def write_docx(body: str, img_map: dict[str, Path]) -> Path:
    document = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>
    {body}
    <w:sectPr>
      <w:pgSz w:w="{A4_W}" w:h="{A4_H}"/>
      <w:pgMar w:top="{MARGIN}" w:right="{MARGIN}" w:bottom="{MARGIN}" w:left="{MARGIN}"/>
    </w:sectPr>
  </w:body>
</w:document>'''
    content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Default Extension="jpg" ContentType="image/jpeg"/>
  <Default Extension="jpeg" ContentType="image/jpeg"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>'''
    rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>'''
    rel_parts = [
        '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
    ]
    media_targets: dict[str, str] = {}
    for rid, path in img_map.items():
        media_name = f"{rid}_{path.name}"
        media_targets[rid] = media_name
        rel_parts.append(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{x(media_name)}"/>'
        )
    doc_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(rel_parts)
        + "</Relationships>"
    )
    now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    core = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
 xmlns:dc="http://purl.org/dc/elements/1.1/"
 xmlns:dcterms="http://purl.org/dc/terms/"
 xmlns:dcmitype="http://purl.org/dc/dcmitype/"
 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>高频电子线路一体化总复习一册</dc:title>
  <dc:creator>Codex</dc:creator>
  <dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>
</cp:coreProperties>'''
    app = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"
 xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>Codex</Application>
</Properties>'''
    last_error: Exception | None = None
    for version in range(DEFAULT_VERSION, DEFAULT_VERSION + 20):
        candidate = output_path(version)
        try:
            with zipfile.ZipFile(candidate, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr("[Content_Types].xml", content_types)
                z.writestr("_rels/.rels", rels)
                z.writestr("word/_rels/document.xml.rels", doc_rels)
                z.writestr("word/document.xml", document)
                z.writestr("word/styles.xml", styles_xml())
                z.writestr("docProps/core.xml", core)
                z.writestr("docProps/app.xml", app)
                for rid, path in img_map.items():
                    if path.exists():
                        z.write(path, f"word/media/{media_targets[rid]}")
            return candidate
        except PermissionError as exc:
            last_error = exc
            continue
    if last_error:
        raise last_error
    raise RuntimeError("无法写出docx文件")


def main() -> None:
    all_cards = load_cards()
    body, img_map = build_doc()
    report = quality_audit(body, len(all_cards), len(img_map))
    out = write_docx(body, img_map)
    for line in report:
        print(line)
    print(out.resolve())


if __name__ == "__main__":
    main()
