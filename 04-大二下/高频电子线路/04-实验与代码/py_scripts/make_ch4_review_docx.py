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


OUT = Path("高频电子线路第4章详细复习讲义_原图增强版_v7.docx")
ASSET_DIR = Path("extracted/ch4_redo_assets")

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
        "load_src": ASSET_DIR / "source_fig_4_3_10_load_characteristics.png",
        "mod_src": ASSET_DIR / "source_fig_4_8_3_collector_modulation.png",
        "pi_src": ASSET_DIR / "source_fig_4_8_4_pi_matching.png",
        "transfer_src": ASSET_DIR / "source_fig_4_8_8_transfer_curve.png",
        "true2014": ASSET_DIR / "true_2014_problem3_crop.png",
        "nonbig": ASSET_DIR / "true_nonbig_ch4_crop.png",
        "shortq": ASSET_DIR / "true_shortq_ch4_crop.png",
    }
    crop_box(Path("extracted/ch4_solution_pages/page-05.png"), assets["load_src"], (250, 1280, 930, 1665), scale=1.55)
    crop_box(Path("extracted/ch4_solution_pages/page-07.png"), assets["mod_src"], (55, 500, 1070, 1515), scale=1.2)
    crop_box(Path("extracted/ch4_solution_pages/page-08.png"), assets["pi_src"], (420, 955, 820, 1250), scale=2.2)
    crop_box(Path("extracted/ch4_solution_pages/page-16.png"), assets["transfer_src"], (450, 900, 760, 1190), scale=2.2)
    save_true_problem_strip(assets["true2014"])
    crop_box(Path("extracted/gaopin_pages/page-71.png"), assets["nonbig"], (105, 155, 900, 1090), scale=1.0)
    crop_box(Path("extracted/gaopin_pages/page-64.png"), assets["shortq"], (95, 635, 900, 1230), scale=1.0)
    return assets


def load_ppt_focus_points() -> list[str]:
    """Read chapter-4 PPT/summary text and pick high-yield statements."""
    source_files = [
        Path("extracted/4谐振功率放大器_ppt_raw_extract.txt"),
        Path("extracted/2026通信电子线路总复习.txt"),
    ]
    fallback = [
        "谐振功放核心考点是：工作状态（欠压/临界/过压）与输出响应（负载、放大、调制特性）的对应关系。",
        "丙类功放高效率来源于小导通角（通常 θc<90°），但要通过谐振回路提取基波。",
        "功率计算主链固定：Vcm、Icm1、IC0 → Po、PD、ηc、Pc。",
        "集电极调幅线性区通常选在过压区中段，便于获得较低失真的包络。",
        "匹配网络题先确定晶体管看到的等效负载 Rp，再反推 L/C 参数。",
        "做题顺序优先“判状态”，再进行公式链计算，最后做量纲与安全性检查。",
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
        "谐振功放",
        "主要技术指标",
        "工作状态",
        "折线法",
        "输入特性",
        "转移特性",
        "输出特性",
        "负载特性",
        "调制特性",
        "放大特性",
        "匹配网络",
        "4-10",
        "4-11",
        "4-16",
        "4-19",
        "4-30",
    ]
    keep_terms = (
        "谐振",
        "功放",
        "欠压",
        "过压",
        "临界",
        "导通角",
        "效率",
        "调幅",
        "匹配",
        "特性",
        "功率",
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
    return points[:8]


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
    parts.append(p("高频电子线路 第4章", "Title"))
    parts.append(p("谐振功率放大器：母题 + 真题 + 非大题详解（原图增强版）", "Subtitle"))
    parts.append(
        callout(
            "使用说明",
            "这版完全按你的要求重做：优先使用题解和真题原图，重点放在母题迁移、变量定义、量纲检查、数学物理直觉，不包含任何一周复习计划。",
            "FFF7E8",
            "E2B45F",
        )
    )

    parts.append(keep_next_heading("一、这一章到底在考什么"))
    parts.append(
        p(
            "一句话：第4章考的是如何让晶体管“短时高效供能”，再让LC谐振回路“只留基波”，从而把直流功率转换成高频正弦输出。"
        )
    )
    parts.append(
        p(
            "从试题结构看，高频题几乎都可化为四条链：状态链（欠压/临界/过压）、能量链（Vcm→Icm1/IC0→Po/PD/η/Pc）、匹配链（先Rp后L/C）、调制链（集电极调幅必须在过压区）。"
        )
    )
    parts.append(
        table(
            [
                ["考试关键词", "物理本质", "做题动作"],
                ["丙类、导通角θc", "导通时间短，管耗降低", "先判断θc<90°，再调用α0、α1"],
                ["欠压/临界/过压", "负载线位置变化", "判断Rp相对变化，再看Po趋势"],
                ["集电极调幅", "用VCC低频变化控制包络", "静态点放在线性段中点，m=1常配VΩm=VCC0/2"],
                ["π型匹配网络", "把外负载变换成管子看到的Rp", "先算Rp，再算X、L、C"],
            ],
            [2200, 4200, 4300],
        )
    )

    parts.append(keep_next_heading("一点五、PPT知识点补充（自动抽取 + 提炼）"))
    parts.append(
        callout(
            "来源说明",
            "优先读取你的课件文本抽取结果，并用第4章题解高频母题做语义补全；目的是让“课件术语”和“解题步骤”一一对应。",
            "FFF7E8",
            "E2B45F",
        )
    )
    parts.append(numbered(ppt_points))
    parts.append(
        callout(
            "用法提示",
            "每次做填选题先回忆1条PPT定义句，再套状态链/能量链，最后做量纲检查，这样记忆和算题会同步强化。",
            "F2F8F3",
            "8ABF8A",
        )
    )

    parts.append(keep_next_heading("二、核心直觉：电流可以丑，电压必须干净"))
    parts.append(
        image_para(
            rid_for[assets["shortq"].name],
            assets["shortq"],
            5.35,
            "图1  真题/模拟题原图：脉冲电流经过谐振后，负载电压仍接近正弦",
        )
    )
    parts.append(
        p(
            "低频功放强调器件线性，高频谐振功放强调“系统线性”：允许集电极电流是尖脉冲，但要求输出回路把谐波滤掉。"
        )
    )
    parts.append(
        callout(
            "记忆锚点",
            "失真首先发生在集电极电流里；负载电压是否失真，主要取决于谐振回路是否只通过基波分量。",
            "F2F8F3",
            "8ABF8A",
        )
    )

    parts.append(keep_next_heading("三、变量词典 + 定义式（基础薄弱必看）"))
    parts.append(
        table(
            [
                ["符号", "定义式", "单位/量纲", "直觉解释"],
                ["VCC", "集电极直流电源电压", "V", "电源给你的电压天花板"],
                ["vCEmin", "vCEmin=icmax/gcr（临界近似）", "V", "管子不进入硬饱和的最低安全余量"],
                ["Vcm", "Vcm=VCC-vCEmin 或 Vcm=ξVCC", "V", "输出基波电压峰值摆幅"],
                ["IC0", "IC0=icmax·α0(θc)", "A", "直流供能电流，决定PD"],
                ["Icm1", "Icm1=icmax·α1(θc)", "A", "能形成基波输出的有效电流"],
                ["Rp", "Rp=Vcm/Icm1", "Ω", "功率管在基波上“看到”的等效负载"],
                ["Po", "Po=0.5·Vcm·Icm1", "W", "输出有用功率"],
                ["PD", "PD=VCC·IC0", "W", "直流输入功率"],
                ["ηc", "ηc=Po/PD", "无量纲", "把直流转成射频的效率"],
                ["Pc", "Pc=PD-Po", "W", "器件耗散，必须小于允许管耗"],
            ],
            [1100, 3300, 1400, 3700],
        )
    )

    parts.append(keep_next_heading("四、量纲法：把难背公式变成可验证"))
    parts.append(
        table(
            [
                ["公式", "量纲检查", "为什么成立"],
                ["PD=VCC·IC0", "V·A=W", "直流电源电压乘平均电流就是输入功率"],
                ["Po=0.5·Vcm·Icm1", "V·A=W", "同频正弦电压电流的峰值乘积取平均需乘1/2"],
                ["Po=Vcm²/(2Rp)", "V²/Ω=W", "由I=V/R替换Icm1得到"],
                ["Po=Icm1²·Rp/2", "A²·Ω=W", "同一功率式的电流版本"],
                ["vCEmin=icmax/gcr", "A/(A/V)=V", "斜率反推横轴电压"],
                ["Rp=Vcm/Icm1", "V/A=Ω", "基波条件下等效欧姆定律"],
            ],
            [2500, 2300, 5000],
        )
    )

    parts.append(keep_next_heading("五、母题4-10：折线法功率计算主链"))
    parts.append(
        callout(
            "题眼",
            "这题不是算术堆砌，而是“先电压边界，再电流分解，再功率收尾”。只要顺序对，数字就不会乱。",
        )
    )
    parts.append(
        numbered(
            [
                "由临界线跨导求vCEmin：vCEmin=icmax/gcr=2.2/0.8=2.75V。",
                "求最大基波电压摆幅：Vcm=VCC-vCEmin=24-2.75=21.25V。",
                "电流分解：Icm1=2.2×0.436=0.96A；IC0=2.2×0.253=0.557A。",
                "输出功率：Po=0.5×21.25×0.96=10.2W。",
                "输入功率：PD=24×0.557=13.36W；效率ηc=10.2/13.36=76.3%。",
                "管耗与等效电阻：Pc=13.36-10.2=3.16W；Rp=21.25/0.96=22.1Ω。",
            ]
        )
    )

    parts.append(keep_next_heading("六、真题迁移：2014-2015 A卷第3题"))
    parts.append(
        image_para(
            rid_for[assets["true2014"].name],
            assets["true2014"],
            5.55,
            "图2  2014-2015 A卷真题截图：计算链与母题4-10同构",
        )
    )
    parts.append(
        p(
            "真题给定VCC=12V、vCEmin=2V、θc=70°、icmax=2.2A、α1=0.436、α0=0.253，本质上是4-10的直接变形。"
        )
    )
    parts.append(
        numbered(
            [
                "Vcm=VCC-vCEmin=10V。",
                "Icm1=2.2×0.436=0.959A；IC0=2.2×0.253=0.557A。",
                "Po=0.5×10×0.959=4.80W。",
                "PD=12×0.557=6.68W，ηc=4.80/6.68=71.8%。",
            ]
        )
    )

    parts.append(keep_next_heading("七、母题4-11：负载特性（欠压/临界/过压）"))
    parts.append(
        image_para(
            rid_for[assets["load_src"].name],
            assets["load_src"],
            5.45,
            "图3  题解原图：图4-3-10 负载特性曲线",
        )
    )
    parts.append(
        table(
            [
                ["Rp变化", "状态迁移", "功率直觉"],
                ["Rp增大一倍", "临界→过压", "Vcm近似不变，Po≈Vcm²/(2Rp)，分母增大，Po约降一半"],
                ["Rp减小一半", "临界→欠压", "Icm1近似不变，Po≈Icm1²Rp/2，Rp变小，Po约降一半"],
                ["天线开路", "强过压风险", "电压抬高，需警惕vCEmax击穿"],
                ["天线短路/失谐", "欠压或异常", "电流与管耗上升，先保器件安全"],
            ],
            [2000, 2300, 4400],
        )
    )

    parts.append(keep_next_heading("八、母题4-16：集电极调幅为什么必须过压"))
    parts.append(
        image_para(
            rid_for[assets["mod_src"].name],
            assets["mod_src"],
            5.65,
            "图4  题解原图：图4-8-3与图4-8-3'，集电极调幅及调制特性",
        )
    )
    parts.append(p("与PPT《4谐振功率放大器》同结论：调幅看的是包络线性，静态点应在过压区线性段中点。"))
    parts.append(
        numbered(
            [
                "把VCC做成“直流+低频调制量”，输出幅度随VCC变化。",
                "只有在过压区线性段，Ucm对VCC变化才近似线性。",
                "m=1常见条件：VΩm=VCC0/2。",
                "最终负载上表现为标准AM波包络。",
            ]
        )
    )

    parts.append(keep_next_heading("九、母题4-19：π型匹配网络（先Rp后L/C）"))
    parts.append(
        image_para(
            rid_for[assets["pi_src"].name],
            assets["pi_src"],
            5.2,
            "图5  题解原图：图4-8-4 π型匹配网络",
        )
    )
    parts.append(
        numbered(
            [
                "先由功率需求算等效负载：R1=Rp=Vcm²/(2Po)，题中得144Ω。",
                "由QL=R1/XC1得XC1=14.4Ω，再得C1≈221pF。",
                "再做阻抗变换得到XL1、XC2，进而得到L1、C2。",
                "顺序不能反：先R2后Rp会导致全链路错误。",
            ]
        )
    )

    parts.append(keep_next_heading("十、母题4-30：转移特性读图 + 中介回路效率"))
    parts.append(
        image_para(
            rid_for[assets["transfer_src"].name],
            assets["transfer_src"],
            4.6,
            "图6  题解原图：图4-8-8 转移特性（核心只读斜率gc）",
        )
    )
    parts.append(
        numbered(
            [
                "由cosθc=(VBB+VBZ)/Vbm反推Vbm≈6V。",
                "由图读gc=(1-0)/(2.6-0.6)=0.5A/V。",
                "icmax=gc·Vbm·(1-cosθc)=1.974A。",
                "Icm1=icmax·α1=0.86A；Vcm=ξVCC=21.6V。",
                "Po=0.5×21.6×0.86=9.29W。",
                "中介回路效率ηk=1-QL/Q0=0.9，故PA=ηkPo=8.36W。",
            ]
        )
    )

    parts.append(keep_next_heading("十一、非大题重做：往年填选逐题卡（去表格版）"))
    parts.append(
        callout(
            "覆盖口径",
            "本节按可读往年卷原题逐题整理：模拟卷8（page-71/72）+ 模拟卷1（page-42/43），并补母题4-10/4-16/4-19中最常被拆成填选的小问。",
            "FFF7E8",
            "E2B45F",
        )
    )
    parts.append(keep_next_heading("十一点一 填空题逐题卡（第4章相关）", 2))
    fill_cards = [
        (
            "填空1（往年卷8）",
            "某高频功率放大器原工作在临界状态，当负载电阻Rp变小时/增大时，工作状态与Ucm如何变化？",
            "Rp变小：欠压，Ucm减小；Rp增大：过压，Ucm增大。",
            "Rp变化先改变等效负载轻重，再改变电压摆幅能力。",
            "先判状态再判量：状态由Rp决定，量值由Po=Vcm²/(2Rp)或Po=Icm1²Rp/2决定。",
            "PPT第4章“负载特性曲线（欠压/临界/过压）”",
            "模拟卷8 第1页 填空3",
        ),
        (
            "填空2（往年卷1）",
            "丙类谐振功放有哪三种工作状态？常用哪三种特性描述其性能？",
            "欠压、临界、过压；负载特性、调制特性、放大特性。",
            "状态描述“负载怎么变”，三特性描述“输出怎么变”。",
            "把状态当自变量、把三特性当响应函数，做题会更像系统题而非死记题。",
            "PPT第4章“工作状态与三类特性”",
            "模拟卷1 第42页 填空4",
        ),
        (
            "填空3（往年卷1）",
            "丙类功放的最佳工作状态与最不安全工作状态分别是什么？",
            "最佳：临界状态；最不安全：强欠压状态。",
            "临界点是效率与失真、安全三者折中点；强欠压常伴随电流/管耗风险。",
            "“最佳”不是某个单一指标最大，而是综合约束下的Pareto平衡点。",
            "PPT第4章“工作状态工程选择”",
            "模拟卷1 第42页 填空10",
        ),
        (
            "填空4（母题4-10）",
            "晶体管集电极效率ηc、器件耗散Pc的定义式是什么？",
            "ηc=Po/PD；Pc=PD-Po。",
            "先能量守恒，再谈效率；效率高不代表器件一定安全。",
            "做题顺序固定为 PD→Po→ηc→Pc，能避免符号错位。",
            "PPT第4章“功率与效率定义”",
            "题解4-10、4-30高频复现小问",
        ),
        (
            "填空5（母题4-16）",
            "集电极调幅要获得线性包络，静态点宜放在什么区域？m=1常配什么条件？",
            "过压区线性段；常用VΩm=VCC0/2。",
            "包络线性来自Ucm对VCC的近似线性，不是来自“调制信号本身好看”。",
            "本质是把低频调制量映射到高频包络斜率，静态点就是线性化工作点。",
            "PPT第4章“集电极调幅特性曲线”",
            "题解4-16及往年调幅小问",
        ),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in fill_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("十一点二 选择题逐题卡（第4章相关）", 2))
    choice_cards = [
        (
            "选择1（往年卷8）",
            "丙类高频功率放大器通角应选：A θ=180°  B 90°<θ<180°  C θ=90°  D θ<90°",
            "D（θ<90°）。",
            "丙类的高效率来自“短导通角”，导通越短，vCE与ic重叠时间越小。",
            "这题对应导通角-效率的单调关系，可当作“相交面积最小化”问题记忆。",
            "PPT第4章“丙类导通角与效率”",
            "模拟卷8 第1页 选择2",
        ),
        (
            "选择2（往年卷8）",
            "谐振功率放大器输入激励为余弦波、临界状态时，集电极电流波形为：A 余弦波 B 尖顶余弦脉冲波 C 有凹陷余弦脉冲波 D 三角波",
            "B（尖顶余弦脉冲波）。",
            "临界点恰是“刚好截断又不过度压扁”的边界形态。",
            "从波形族看，临界波形是欠压与过压之间的分界模板。",
            "PPT第4章“集电极电流波形族”",
            "模拟卷8 第1页 选择4",
        ),
        (
            "选择3（往年卷8）",
            "利用谐振功率放大器的超调制特性完成振幅调制时，功放工作状态应选：A 欠压 B 临界 C 过压 D 任意",
            "A（欠压）。",
            "超调制利用的是调制特性曲线的非线性区，欠压侧更容易形成该特性。",
            "这是“目标特性反推工作区”的题：先问想要线性/非线性，再选状态。",
            "PPT第4章“调制特性与工作区”",
            "模拟卷8 第2页 选择6",
        ),
        (
            "选择4（往年卷1）",
            "影响丙类谐振功放性能的主要参数不包括：A Vcc  B VBB  C Ubm  D Ri",
            "D（Ri）。",
            "丙类功放核心由电源/偏置/激励决定，输入电阻Ri不是主导性能参数。",
            "先分‘控制量’与‘响应量’：Ri多是结果性参数，不是主要设计自由度。",
            "PPT第4章“主要参数敏感性”",
            "模拟卷1 第43页 选择8",
        ),
        (
            "选择5（母题4-19）",
            "若已知Po、VCC、ξ，匹配网络设计第一步应先求：A C1  B L1  C Rp  D Q0",
            "C（先求Rp）。",
            "不先把“管子看到的负载”定住，后续L/C都没有参照。",
            "匹配题本质是边界条件题：Rp是边界，元件值是实现。",
            "PPT第4章“π型网络设计顺序”",
            "题解4-19高频复现选项",
        ),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in choice_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("十一点三 判断题逐题卡（第4章相关）", 2))
    judge_cards = [
        (
            "判断1（往年卷8）",
            "命题：LC回路品质因数Q值愈小，其选频能力愈强。",
            "×。",
            "Q越大，谐振峰越尖，选择性越强。",
            "把Q当“频谱筛子的锋利度”最容易记牢。",
            "PPT第4章/第2章“Q与选择性”",
            "模拟卷8 第73页 判断9",
        ),
        (
            "判断2（概念强化）",
            "命题：丙类谐振功率放大器依赖器件本身线性区工作来得到正弦输出。",
            "×。",
            "它允许集电极电流脉冲失真，靠谐振回路提取基波。",
            "第4章是“系统线性”而非“器件线性”的典型。",
            "PPT第4章“谐振选频与基波提取”",
            "母题4-10/4-11同构",
        ),
        (
            "判断3（概念强化）",
            "命题：临界状态是欠压与过压状态的分界点。",
            "√。",
            "临界点的物理意义就是状态边界。",
            "很多趋势题都应先定位这条边界再判断方向。",
            "PPT第4章“负载特性与状态分界”",
            "母题4-11",
        ),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in judge_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))
    parts.append(
        qa_block(
            "非大题速判模板",
            "第4章填选题拿到后，第一眼该怎么走步骤？",
            "先判状态（欠压/临界/过压）→ 再判链路（电压摆幅链 or 电流分解链）→ 最后判物理角色（供能/选频/匹配）。",
            "第4章很多题的差别只在数据，不在结构；先抓结构能稳定拿分。",
            "把题目映射到“状态机 + 能量链”，本质上是同一模型反复投影。",
            "PPT第4章总框图与各特性曲线",
            "第4章往年填选通用解题顺序",
        )
    )

    parts.append(keep_next_heading("十二、最后压缩：一张脑图"))
    parts.append(
        table(
            [
                ["链路", "一句话", "对应题型"],
                ["能量链", "Vcm→Icm1/IC0→Po/PD/η/Pc/Rp", "4-10、4-30、2014真题"],
                ["状态链", "Rp小欠压，Rp大过压，临界是分界", "4-11与判断题"],
                ["调制链", "集电极调幅放过压，m=1取线性中点", "4-16与非大题"],
                ["匹配链", "先算Rp，再设计π网络元件", "4-19"],
            ],
            [1800, 5200, 2700],
        )
    )
    parts.append(
        callout(
            "本章收尾",
            "做题时先判断状态，再走能量链，最后检查量纲和器件安全，第四章计算题会稳定很多。",
            "F6F9FC",
            "9DB2C5",
        )
    )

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
