# -*- coding: utf-8 -*-
from __future__ import annotations

import math
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont


OUT = Path("高频电子线路第6章详细复习讲义_原图增强版_v2.docx")
ASSET_DIR = Path("extracted/ch6_redo_assets")

A4_W = 11906
A4_H = 16838
MARGIN = 900
CONTENT_W = A4_W - 2 * MARGIN
EMU_PER_INCH = 914400


def find_font() -> str | None:
    candidates = [
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("C:/Windows/Fonts/simsun.ttc"),
        Path("C:/Windows/Fonts/arial.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return str(path)
    return None


FONT_PATH = find_font()
if FONT_PATH:
    plt.rcParams["font.sans-serif"] = [Path(FONT_PATH).stem, "Microsoft YaHei", "SimHei", "Arial"]
plt.rcParams["axes.unicode_minus"] = False


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if FONT_PATH:
        return ImageFont.truetype(FONT_PATH, size=size)
    return ImageFont.load_default()


def ensure_assets() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)


def save_waveform_filter(path: Path) -> None:
    # Legacy plotting helper kept for compatibility; currently unused.
    Image.new("RGB", (16, 16), "white").save(path)


def save_power_chain(path: Path) -> None:
    # Legacy plotting helper kept for compatibility; currently unused.
    Image.new("RGB", (16, 16), "white").save(path)


def save_load_states(path: Path) -> None:
    # Legacy plotting helper kept for compatibility; currently unused.
    Image.new("RGB", (16, 16), "white").save(path)


def save_collector_modulation(path: Path) -> None:
    # Legacy plotting helper kept for compatibility; currently unused.
    Image.new("RGB", (16, 16), "white").save(path)


def save_pi_matching(path: Path) -> None:
    # Legacy plotting helper kept for compatibility; currently unused.
    Image.new("RGB", (16, 16), "white").save(path)

def crop_box(src: Path, dst: Path, box: tuple[int, int, int, int], scale: float = 1.0) -> None:
    im = Image.open(src).convert("RGB")
    crop = im.crop(box)
    if scale != 1:
        crop = crop.resize((int(crop.width * scale), int(crop.height * scale)), Image.Resampling.LANCZOS)
    crop.save(dst)


def save_true_problem_strip(path: Path) -> None:
    # PDF file page-37 is the printed page with the start of problem 3;
    # file page-38 continues with the circuit diagram. Keep both as one exam anchor.
    p37 = Image.open("extracted/gaopin_pages/page-37.png").convert("RGB").crop((95, 1015, 910, 1365))
    p38 = Image.open("extracted/gaopin_pages/page-38.png").convert("RGB").crop((100, 95, 900, 610))
    w = max(p37.width, p38.width)
    canvas = Image.new("RGB", (w, p37.height + p38.height + 24), "white")
    canvas.paste(p37, ((w - p37.width) // 2, 0))
    canvas.paste(p38, ((w - p38.width) // 2, p37.height + 24))
    canvas.save(path)


def save_assets() -> dict[str, Path]:
    ensure_assets()
    assets = {
        "gm_wave": ASSET_DIR / "source_fig_7_8_gm_wave.png",
        "diff_pair": ASSET_DIR / "source_fig_7_9_diff_pair.png",
        "bg314": ASSET_DIR / "source_fig_7_12_bg314.png",
        "diode_balance": ASSET_DIR / "source_fig_7_15_diode_balance.png",
        "bridge_table": ASSET_DIR / "source_fig_7_27_bridge_table.png",
        "ssb_chain": ASSET_DIR / "source_fig_7_28_ssb_chain.png",
        "true_big": ASSET_DIR / "true_ch6_big_problem_crop.png",
    }
    crop_box(Path("extracted/ch7_solution_pages/page-08.png"), assets["gm_wave"], (265, 610, 975, 1545), scale=1.2)
    crop_box(Path("extracted/ch7_solution_pages/page-10.png"), assets["diff_pair"], (410, 100, 860, 700), scale=1.35)
    crop_box(Path("extracted/ch7_solution_pages/page-14.png"), assets["bg314"], (255, 70, 980, 1020), scale=1.15)
    crop_box(Path("extracted/ch7_solution_pages/page-19.png"), assets["diode_balance"], (180, 135, 1065, 860), scale=1.2)
    crop_box(Path("extracted/ch7_solution_pages/page-28.png"), assets["bridge_table"], (95, 70, 1140, 1170), scale=1.1)
    crop_box(Path("extracted/ch7_solution_pages/page-28.png"), assets["ssb_chain"], (180, 1070, 1115, 1585), scale=1.25)
    crop_box(Path("extracted/gaopin_pages/page-38.png"), assets["true_big"], (140, 760, 935, 1285), scale=1.0)
    return assets


def load_ppt_focus_points() -> list[str]:
    """Read chapter-6 related PPT text and pick high-yield statements."""
    source_files = [
        Path("extracted/6.频谱线性搬移电路_ppt_raw_extract.txt"),
        Path("extracted/7频谱线性搬移电路V10_pptx.txt"),
        Path("extracted/2026通信电子线路总复习.txt"),
    ]
    fallback = [
        "混频实质是频谱线性搬移，关键是获得两个输入信号的乘积项。",
        "混频器核心指标：混频增益、噪声系数、1dB 压缩点、隔离度。",
        "线性时变条件下，变频增益与变频跨导 gmc 成正比。",
        "平衡混频器通过电路对称性抑制部分无用组合分量。",
    ]
    existing = [p for p in source_files if p.exists()]
    if not existing:
        return fallback

    lines: list[str] = []
    for path in existing:
        for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = raw.strip().lstrip("●•").strip()
            if len(s) >= 6:
                lines.append(s)

    keywords = [
        "第 6 章",
        "线性时变分析法",
        "单二极管电路",
        "二极管平衡电路",
        "混频的实质是频谱的线性搬移",
        "关键是要获得两个输入信号的乘积",
        "混频器的主要技术指标",
        "混频增益是指",
        "噪声系数是指",
        "1dB压缩电平",
        "隔离度定义",
        "满足线性时变条件",
        "变频增益与gmc成正比",
        "平衡混频器或环形混频器",
        "优点： 噪声低、电路简单、组合分量少",
        "模拟乘法器混频具有以下优点",
        "6-7",
        "6-9",
    ]
    keep_terms = (
        "频谱",
        "搬移",
        "混频",
        "变频",
        "线性时变",
        "二极管",
        "平衡",
        "增益",
        "噪声",
        "隔离",
    )
    points: list[str] = []
    for key in keywords:
        for ln in lines:
            if key in ln and any(term in ln for term in keep_terms):
                if ln not in points:
                    points.append(ln)
                break
    for item in fallback:
        if item not in points:
            points.append(item)
    return points[:10]


def x(text: object) -> str:
    return escape(str(text), {'"': "&quot;"})


def r(text: str, bold: bool = False, color: str | None = None, size: int | None = None, mono: bool = False) -> str:
    east = "Microsoft YaHei"
    ascii_font = "Consolas" if mono else "Arial"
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


def caption(text: str) -> str:
    return p(text, "Caption")


def keep_next_heading(text: str, level: int = 1) -> str:
    style = "Heading1" if level == 1 else "Heading2"
    return p(text, style)


def numbered(items: list[str]) -> str:
    return "".join(p(f"{i}. {item}", "ListText") for i, item in enumerate(items, 1))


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

def qa_block(
    tag: str,
    stem: str,
    answer: str,
    intuition: str,
    high_view: str,
    ppt_anchor: str,
    source: str,
) -> str:
    block: list[str] = []
    block.append(p_runs([r(tag, bold=True, color="1F4E79"), r(f"  ｜来源：{source}", color="5E6D7A")], "QAHeader"))
    block.append(p_runs([r("题干：", bold=True, color="355D7A"), r(stem)], "QABody"))
    block.append(p_runs([r("答案：", bold=True, color="1D6F2E"), r(answer, bold=True, color="1D6F2E")], "QABody"))
    block.append(p_runs([r("物理直觉：", bold=True, color="355D7A"), r(intuition)], "QABody"))
    block.append(p_runs([r("高观点：", bold=True, color="355D7A"), r(high_view)], "QABody"))
    block.append(p_runs([r("PPT落点：", bold=True, color="7A5B1F"), r(ppt_anchor)], "QABody"))
    return "".join(block)


def image_para(rid: str, path: Path, width_in: float = 5.9, caption_text: str | None = None) -> str:
    im = Image.open(path)
    ratio = im.height / im.width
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


def build_doc(assets: dict[str, Path]) -> tuple[str, dict[str, Path]]:
    img_map = {f"rIdImg{i}": path for i, path in enumerate(assets.values(), 1)}
    rid_for = {path.name: rid for rid, path in img_map.items()}
    ppt_points = load_ppt_focus_points()

    parts: list[str] = []
    parts.append(p("高频电子线路 第6章", "Title"))
    parts.append(p("频谱线性搬移电路：母题 + 真题 + 填选逐题解析（原图增强版）", "Subtitle"))
    parts.append(
        callout(
            "使用说明",
            "本章严格按你的要求：突出数学物理直觉、变量定义和量纲检验；母题优先用经典原图；填选用逐题卡片，不用大表格。",
            "FFF7E8",
            "E2B45F",
        )
    )

    parts.append(keep_next_heading("一、本章在考什么（先立总框架）"))
    parts.append(p("总复习文件对第6章点名：线性时变分析法、单二极管变频电路、二极管平衡变频电路。考试侧重点是“频谱怎么搬移、哪些项被保留、哪些项要滤掉”。"))
    parts.append(
        table(
            [
                ["考试语言", "物理本质", "做题动作"],
                ["线性时变/开关函数法", "器件参数随本振周期变化", "先写g(t)傅里叶，再看与输入相乘后的和频差频"],
                ["变频跨导gc", "输入到输出的频谱搬移效率", "先求gc，再求转换增益/输出幅度"],
                ["单二极管变频", "有用项+杂散项并存", "判导通角与工作区，再决定滤波器中心频率和带宽"],
                ["平衡/双平衡变频", "抑制某些本振泄漏与偶次项", "先判电路对称性，再判剩余频谱分量"],
            ],
            [2300, 4200, 4200],
        )
    )

    parts.append(keep_next_heading("一点五、PPT知识点补充（可直接背诵）"))
    parts.append(
        callout(
            "来源说明",
            "本节联合读取第6章课件抽取文本与《7频谱线性搬移电路V10》对应章节，再按母题结构做补全，用于快速触发“定义—指标—判题动作”。",
            "FFF7E8",
            "E2B45F",
        )
    )
    parts.append(numbered(ppt_points))
    parts.append(
        callout(
            "怎么用这些句子",
            "做题先在脑内调用定义句（混频实质=乘法生频），再调用指标句（增益/噪声/压缩/隔离）决定答题语言，最后回到计算式。",
            "F2F8F3",
            "8ABF8A",
        )
    )

    parts.append(keep_next_heading("二、核心直觉：变频就是“乘法”"))
    parts.append(
        image_para(
            rid_for[assets["gm_wave"].name],
            assets["gm_wave"],
            5.35,
            "图1  题解原图：题图7-8，时变跨导g(t)与开关波形的关系",
        )
    )
    parts.append(p("数学上：u_o(t)≈g(t)·u_s(t)，若g(t)含cosω_L t分量，就会把输入ω_s搬到ω_s±ω_L。物理上：本振不是“直接输出频率”，而是“周期性改写器件参数”来实现频谱平移。"))
    parts.append(
        callout(
            "一眼记忆",
            "第6章最稳的思路：先看“乘法源”是什么（非线性 or 时变），再看“目标频率”是什么（和频/差频），最后看“滤波器只留哪一段”。",
            "F2F8F3",
            "8ABF8A",
        )
    )

    parts.append(keep_next_heading("三、变量词典（新变量先定义）"))
    parts.append(
        table(
            [
                ["符号", "定义式", "单位", "直觉解释"],
                ["u_s(t)", "输入信号（被搬移信号）", "V", "待平移的“原频谱”"],
                ["u_L(t)", "本振信号", "V", "决定平移步长ω_L"],
                ["g(t)", "时变跨导/时变电导", "S", "频谱搬移的核心操作量"],
                ["g_c", "变频跨导（基波分量）", "S", "差频/和频通道的有效耦合强度"],
                ["ω_s, ω_L, ω_I", "信号/本振/中频角频率", "rad/s", "常有ω_I=|ω_L-ω_s|"],
                ["f_s, f_L, f_I", "对应频率", "Hz", "收发系统更常用的频率量"],
                ["K1(ωt),K2(ωt)", "开关函数及其谐波展开", "无量纲", "决定杂散谱和有用谱比例"],
                ["P_I1dB, P_In3", "1dB压缩点/三阶交调截点", "dBm", "混频线性与动态范围指标"],
                ["B_s, B_I", "信号带宽/中频带宽", "Hz", "滤波器设计边界条件"],
            ],
            [1250, 3000, 1100, 3850],
        )
    )

    parts.append(keep_next_heading("四、母题1：线性时变法与“乘法生频”"))
    parts.append(
        image_para(
            rid_for[assets["diff_pair"].name],
            assets["diff_pair"],
            4.8,
            "图2  题解原图：题图7-9，单差分对的时变跨导模型",
        )
    )
    parts.append(
        numbered(
            [
                "把器件等效成 i_o(t)=g(t)u_s(t)+I_0(t)。",
                "将g(t)展开到基波或所需谐波：g(t)=g_0+g_1cosω_L t+…",
                "与u_s(t)=V_scosω_s t相乘后自动出现ω_s±ω_L项。",
                "根据目标（上变频/下变频/调制/解调）选择滤波器中心频率。",
            ]
        )
    )

    parts.append(keep_next_heading("五、母题2：BG314模拟乘法器一题多用（调幅/解调/混频）"))
    parts.append(
        image_para(
            rid_for[assets["bg314"].name],
            assets["bg314"],
            5.25,
            "图3  题解原图：题图7-12，BG314与内部乘法关系",
        )
    )
    parts.append(
        callout(
            "做题主链",
            "乘法器本质：u_o(t)=A_M u_x(t)u_y(t)。把x端/y端分别放“载波、本振、调制信号”即可统一解释AM、DSB、同步检波与混频。",
        )
    )
    parts.append(
        numbered(
            [
                "若u_x=cosω_c t, u_y=cosΩt：输出是DSB（ω_c±Ω）。",
                "若u_x=已调波, u_y=cosω_r t：低通后得到解调基带。",
                "若u_x=cosω_s t, u_y=cosω_L t：带通可取和频/差频。",
                "所有题都可归到“乘法后频谱 + 滤波截取”二步。"
            ]
        )
    )

    parts.append(keep_next_heading("六、母题3：单二极管与平衡电路的频谱差别"))
    parts.append(
        image_para(
            rid_for[assets["diode_balance"].name],
            assets["diode_balance"],
            5.25,
            "图4  题解原图：题图7-15，二极管平衡/桥式电路谱线特点",
        )
    )
    parts.append(p("单二极管结构里，本振泄漏和高次杂散通常更重；平衡结构利用对称性抑制部分无用谱线，因此工程上更常见。"))
    parts.append(
        callout(
            "高观点",
            "“平衡”不是为了好看，而是在频域中主动消零某些项。对称性 = 频谱选择性的结构化先验。",
            "F6F9FC",
            "9DB2C5",
        )
    )

    parts.append(keep_next_heading("七、母题4：功能-输入-滤波三联映射"))
    parts.append(
        image_para(
            rid_for[assets["bridge_table"].name],
            assets["bridge_table"],
            5.4,
            "图5  题解原图：题图7-27/题表1，桥式电路实现DSB/SSB/解调/混频",
        )
    )
    parts.append(
        numbered(
            [
                "先定功能（AM/DSB/SSB/混频/解调）。",
                "再定u1、u2分别放什么（载波/本振/调制/已调）。",
                "最后定滤波器类型与中心频率（低通 or 带通，f_c / f_I / f_c±F）。",
                "本章大量综合题都能用这个三联映射秒拆。"
            ]
        )
    )

    parts.append(keep_next_heading("八、真题锚点：二次混频接收机综合题"))
    parts.append(
        image_para(
            rid_for[assets["true_big"].name],
            assets["true_big"],
            5.55,
            "图6  往年大题原图：二次混频接收机（含第一/第二中频链路）",
        )
    )
    parts.append(
        numbered(
            [
                "先写两次混频关系：f_I1=|f_L1-f_S|，f_I2=|f_L2-f_I1|。",
                "再根据已知调制类型写两处“混频输入信号表达式”。",
                "第三步判为什么用二次混频：镜像抑制、选频实现、工程可实现性。",
                "最后统一到“频谱搬移链路图”：输入→一混→中频滤波→二混→二中频滤波。"
            ]
        )
    )

    parts.append(keep_next_heading("九、延伸母题：单边带发射机链路"))
    parts.append(
        image_para(
            rid_for[assets["ssb_chain"].name],
            assets["ssb_chain"],
            5.35,
            "图7  题解原图：题图7-28，DSB→滤波取单边带→再次混频上变",
        )
    )
    parts.append(
        callout(
            "频谱链直觉",
            "很多同学把“调制、滤波、混频”分开背，容易乱。更好的做法是把每个模块当频谱算子：乘法生成新谱，滤波删谱，功放保谱。",
            "FDF9F3",
            "C9D9A9",
        )
    )

    parts.append(keep_next_heading("十、非大题全覆盖：第6章相关填选逐题卡（去表格版）"))
    parts.append(
        callout(
            "覆盖口径",
            "本节以可读往年卷原题为主：模拟卷8（page-71）+ 模拟卷1（page-42/43），并结合6-7/6-9对应母题补充理解。",
            "FFF7E8",
            "E2B45F",
        )
    )

    parts.append(keep_next_heading("十点一 填空题逐题卡（第6章相关）", 2))
    fill_cards = [
        (
            "填空1（往年卷8）",
            "模拟乘法器的应用很广，可用于实现____、____和____等频谱搬移功能。",
            "调幅、同步检波、混频。",
            "三者底层都是“乘法+滤波”的不同配置。",
            "把电路功能统一抽象成频谱算子，迁移题就不怕变形。",
            "PPT第6章“频谱线性搬移的功能统一”",
            "模拟卷8 第1页 填空4",
        ),
        (
            "填空2（往年卷1）",
            "根据频率变换特点，频率变换电路分为____和____。",
            "频谱搬移电路、频谱非线性变换电路。",
            "前者核心是线性时变乘法，后者会引入更复杂失真谱。",
            "考试中看到“本振+信号乘积项”优先归入频谱搬移模型。",
            "PPT第6章“频率变换电路分类”",
            "模拟卷1 第42页 填空7",
        ),
        (
            "填空3（往年卷8）",
            "按所用非线性器件不同，混频器可分为____、____和____等。",
            "二极管混频器、三极管混频器、场效应管混频器。",
            "器件不同导致跨导模型与杂散谱结构不同。",
            "先判器件模型，再判频谱项，计算就顺。",
            "PPT第6章“常见混频器拓扑与器件”",
            "模拟卷8 第1页 填空5",
        ),
        (
            "填空4（母题6-7）",
            "线性时变法里，若g(t)含本振基波cosωL t，输入信号cosωs t在输出出现的关键频率是____。",
            "ωs+ωL 与 |ωs-ωL|。",
            "两余弦相乘必生和差频，这是第6章计算“总母式”。",
            "任何复杂电路先化成“乘法核”后，频谱只会在和差频规则上扩展。",
            "PPT第6章“线性时变分析法”",
            "题解6-7同构（见第7章7-7/7-8）",
        ),
        (
            "填空5（母题6-9）",
            "差分变频电路常把输出电流写成 i_o(t)=____·K(ωLt)（小信号近似）。",
            "A(1+ku_s) 或等效系数形式（本质是“慢变包络×本振开关函数”）。",
            "本振决定开关节奏，信号决定包络权重。",
            "在多参数题中先把“与ωL相关”和“与ωs相关”分组，计算更稳。",
            "PPT第6章“差分/平衡变频电路”",
            "题解6-9同构（见第7章7-9）",
        ),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in fill_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("十点二 选择题逐题卡（第6章相关）", 2))
    choice_cards = [
        (
            "选择1（往年卷1）",
            "下列电路不属于频谱搬移电路的是：A调幅电路 B调频电路 C检波电路 D变频电路",
            "B（调频电路）。",
            "频谱搬移关注“中心频率平移”；调频是角度调制，不是该类模型。",
            "先判断是“搬移”还是“角调”是本题关键。",
            "PPT第6章“频谱搬移电路范围”",
            "模拟卷1 第43页 选择6",
        ),
        (
            "选择2（往年卷1）",
            "要本振功率大、互影响小、放大倍数大，混频器注入方式宜选：A基极输入、发射极注入 B基极输入、基极注入 C发射极输入、基极注入 D发射极输入、发射极注入",
            "A。",
            "分端注入减少耦合牵制，更容易兼顾本振驱动和信号线性。",
            "工程题里“隔离本振与信号”常是隐藏考点。",
            "PPT第6章“混频器注入方式比较”",
            "模拟卷1 第43页 选择10",
        ),
        (
            "选择3（判断改编）",
            "命题：利用非线性器件的相乘作用可以实现频谱搬移。A正确 B错误",
            "A（正确）。",
            "相乘在频域中对应卷积，会把谱线搬到和差频位置。",
            "把“时域乘法↔频域卷积”当成本章总定理。",
            "PPT第6章“频谱搬移原理”",
            "模拟卷1 第43页 判断6",
        ),
        (
            "选择4（母题6-7）",
            "若输出表达式中不含两个输入信号乘积项，电路对下列功能的支持为：A可混频 B可调幅 C可解调 D都不能",
            "D。",
            "没有乘积项就没有频谱搬移，功能链直接断掉。",
            "“看乘积项”是第6章最快判题准则。",
            "PPT第6章“线性时变条件”",
            "题解6-7同构（见第7章7-7）",
        ),
        (
            "选择5（母题6-9）",
            "关于平衡混频器，下列更准确的是：A只提高输出电平 B只降低失真 C可抑制部分本振泄漏与偶次杂散 D不影响频谱",
            "C。",
            "平衡结构的收益主要来自对称性消项，不是简单增益提升。",
            "结构对称 = 频域约束，这是一类非常通用的工程思想。",
            "PPT第6章“平衡混频器优势”",
            "题解6-9同构（见第7章7-10~7-12）",
        ),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in choice_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("十点三 判断题逐题卡（第6章相关）", 2))
    judge_cards = [
        (
            "判断1（概念强化）",
            "命题：混频电路是一类通过非线性/时变机制实现频谱搬移的电路。",
            "√。",
            "核心是生成乘积项，再由滤波器选出目标和差频。",
            "“非线性器件”与“可控搬移”并不矛盾。",
            "PPT第6章“频谱搬移机理”",
            "模拟卷9 第78页 判断9（同构）",
        ),
        (
            "判断2（母题6-7）",
            "命题：只要输入输出端都接了信号，即使没有乘积项也可以实现稳定变频。",
            "×。",
            "没有乘积项就没有和差频，也就谈不上频谱搬移。",
            "看到表达式先找乘积项，这是第6章第一判据。",
            "PPT第6章“线性时变分析法”",
            "题解6-7同构",
        ),
        (
            "判断3（母题6-9）",
            "命题：平衡混频器的优势主要来自对称性，可抑制部分本振泄漏和杂散。",
            "√。",
            "结构对称会让某些分量在输出端相消。",
            "“电路对称→频谱消项”是非常通用的工程思想。",
            "PPT第6章“平衡混频器优势”",
            "题解6-9同构",
        ),
        (
            "判断4（往年卷1同构）",
            "命题：调频电路属于典型频谱线性搬移电路。",
            "×。",
            "调频属于角度调制，机制与线性搬移模型不同。",
            "先判“中心频率平移”还是“瞬时频率变化”。",
            "PPT第6章“频谱搬移范围”",
            "模拟卷1 第43页 选择6（同构判断）",
        ),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in judge_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("十一、最后压缩：一页通关清单"))
    parts.append(
        table(
            [
                ["链路", "一句话", "对应母题"],
                ["乘法链", "u_o≈g(t)u_s，先找g(t)的谐波", "6-7"],
                ["频率链", "目标频率先定fI=|fL-fs|，再推fL", "6-9与综合题"],
                ["结构链", "单端看全谱，平衡看消项", "6-9与平衡变频题"],
                ["滤波链", "带通取和/差频，低通取基带", "调制/解调/混频通用"],
                ["指标链", "gc、P1dB、IP3联合看动态范围", "工程型选择题"],
            ],
            [1800, 5200, 2700],
        )
    )
    parts.append(callout("本章收尾", "第6章拿分关键是“看见乘法、就想和差频；看见功能、就反推输入与滤波器”。这会让大题和填选统一起来。", "F6F9FC", "9DB2C5"))

    return "".join(parts), img_map
def styles_xml() -> str:
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="Microsoft YaHei" w:hAnsi="Arial"/><w:sz w:val="22"/></w:rPr>
    <w:pPr><w:spacing w:after="120" w:line="310" w:lineRule="auto"/></w:pPr>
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
  <w:style w:type="paragraph" w:styleId="Caption">
    <w:name w:val="Caption"/><w:basedOn w:val="Normal"/>
    <w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="Microsoft YaHei" w:hAnsi="Arial"/><w:sz w:val="19"/><w:color w:val="66727F"/></w:rPr>
    <w:pPr><w:jc w:val="center"/><w:spacing w:after="180"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="ListText">
    <w:name w:val="List Text"/><w:basedOn w:val="Normal"/>
    <w:pPr><w:ind w:left="280" w:hanging="220"/><w:spacing w:after="90"/></w:pPr>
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


def write_docx(body: str, img_map: dict[str, Path]) -> None:
    document = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
 xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
 xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
 xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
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
    doc_rels_parts = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
        '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
    ]
    for rid, path in img_map.items():
        doc_rels_parts.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{x(path.name)}"/>')
    doc_rels_parts.append("</Relationships>")
    doc_rels = "".join(doc_rels_parts)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    core = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
 xmlns:dc="http://purl.org/dc/elements/1.1/"
 xmlns:dcterms="http://purl.org/dc/terms/"
 xmlns:dcmitype="http://purl.org/dc/dcmitype/"
 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>楂橀鐢靛瓙绾胯矾绗?绔犲浘鍍忓寲澶嶄範璁蹭箟</dc:title>
  <dc:creator>Codex</dc:creator>
  <dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>
</cp:coreProperties>'''
    app = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"
 xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>Codex</Application>
</Properties>'''
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/_rels/document.xml.rels", doc_rels)
        z.writestr("word/document.xml", document)
        z.writestr("word/styles.xml", styles_xml())
        z.writestr("docProps/core.xml", core)
        z.writestr("docProps/app.xml", app)
        for rid, path in img_map.items():
            z.write(path, f"word/media/{path.name}")


def main() -> None:
    assets = save_assets()
    body, img_map = build_doc(assets)
    write_docx(body, img_map)
    print(OUT.resolve())


if __name__ == "__main__":
    main()
