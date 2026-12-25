# -*- coding: utf-8 -*-
from __future__ import annotations

import ast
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


OUT = Path("高频电子线路_往年非大题速刷_4-8章_v2.docx")
ASSET_DIR = Path("extracted/nonbig_quick_assets")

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
    return {}


def load_ppt_focus_points() -> list[str]:
    """Read chapter-4~8 PPT/summary text and pick high-yield statements for quick recall."""
    ppt_files = [
        Path("extracted/2026通信电子线路总复习.txt"),
        Path("extracted/7频谱线性搬移电路V10_pptx.txt"),
        Path("extracted/8.1调角波的基本特征_pptx.txt"),
        Path("extracted/8.2.1调频电路-直接调频与间接调频_pptx.txt"),
        Path("extracted/8.2.2调频电路-变容二极管直接调频电路_pptx.txt"),
        Path("extracted/8.3.1调频波的解调-限幅鉴频方法概述_pptx.txt"),
        Path("extracted/8.4.1调频波的解调-比例鉴频器_pptx.txt"),
    ]
    existing = [p for p in ppt_files if p.exists()]
    if not existing:
        return [
            "第4章：先判欠压/临界/过压，再走功率链与效率链。",
            "第5章：振荡器先判相位条件，再判幅度条件和稳定条件。",
            "第6章：频谱搬移本质是乘法生和差频，滤波器决定保留项。",
            "第7章：AM/DSB/SSB按边带保留策略区分。",
            "第8章：FM/PM先分被调变量，再看鉴频线性范围。",
        ]
    lines: list[str] = []
    for p in existing:
        lines.extend([ln.strip() for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.strip()])
    keywords = [
        "谐振功放",
        "振荡器",
        "线性时变分析法",
        "混频的实质是频谱的线性搬移",
        "调幅",
        "先对调制信号积分，再用积分以后的信号调相，也可实现调频",
        "先对调制信号积分，再用积分以后的信号调相，也可实现调频",
        "调频电路的调频特性上，在原点附近的单位调制电压变化产生的频偏称为调制灵敏度",
        "直接调频的优点",
        "间接调频的优缺点",
        "调频波的解调称为频率检波，简称鉴频",
        "鉴频特性： 鉴频电路输出低频解调电压与输入调频信号瞬时频偏的关系",
        "要求鉴频特性的线性范围",
        "限幅器的应用",
        "比例鉴频器",
        "输出电压并不取决于VD1和VD2本身的大小，而只取决于它们的比值或比例",
    ]
    points: list[str] = []
    for key in keywords:
        for ln in lines:
            if key in ln:
                if ln not in points:
                    points.append(ln)
                break
    fallback = [
        "第4章：负载特性题先判状态，再判功率趋势，最后验算量纲。",
        "第5章：振荡三条件里，相位闭合是拓扑约束，幅度条件是能量约束。",
        "第6章：只要出现乘积项，就会产生和频/差频分量。",
        "第7章：同步检波硬条件是“同频同相”。",
        "第8章：间接调频=积分+调相；倍频会放大fc和Δf而不改变Ω。",
    ]
    for item in fallback:
        if item not in points:
            points.append(item)
    if not points:
        return fallback
    return points[:10]


Card = tuple[str, str, str, str, str, str, str]


def extract_card_lists(script_path: Path) -> dict[str, list[Card]]:
    """Parse chapter script and extract fill/choice/judge card tuples."""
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


def load_chapter_card_bank() -> list[tuple[str, dict[str, list[Card]]]]:
    chapter_scripts = [
        ("第4章", Path("py_scripts/make_ch4_review_docx.py")),
        ("第5章", Path("py_scripts/make_ch5_review_docx.py")),
        ("第6章", Path("py_scripts/make_ch6_review_docx.py")),
        ("第7章", Path("py_scripts/make_ch7_review_docx.py")),
        ("第8章", Path("py_scripts/make_ch8_review_docx.py")),
    ]
    bank: list[tuple[str, dict[str, list[Card]]]] = []
    for chapter, script in chapter_scripts:
        bank.append((chapter, extract_card_lists(script)))
    return bank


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
    img_map: dict[str, Path] = {}
    ppt_points = load_ppt_focus_points()
    chapter_bank = load_chapter_card_bank()

    parts: list[str] = []
    parts.append(p("高频电子线路 往年非大题速刷册", "Title"))
    parts.append(p("第4-8章｜填空+选择+判断｜逐题卡全覆盖（答案+直觉+高观点+PPT落点）", "Subtitle"))
    parts.append(
        callout(
            "使用说明",
            "这份文档专门用来临考冲刺：不讲长大题，只刷高频非大题。题目自动抽取自第4-8章脚本的往年题卡，每题按“题干-答案-直觉-高观点-PPT落点”统一格式整理。",
            "FFF7E8",
            "E2B45F",
        )
    )

    parts.append(keep_next_heading("一、总框架（先抓得分结构）"))
    parts.append(p("非大题主要在考“概念判别 + 快速计算 + 框图辨认”。第4章偏状态与效率，第5章偏振荡判据，第6/7章偏频谱搬移，第8章偏角调与鉴频。"))
    total_fill = sum(len(cards["fill"]) for _, cards in chapter_bank)
    total_choice = sum(len(cards["choice"]) for _, cards in chapter_bank)
    total_judge = sum(len(cards["judge"]) for _, cards in chapter_bank)
    parts.append(
        table(
            [
                ["章节", "常考点", "快做动作", "本册收录量"],
                ["第4章", "欠压/临界/过压，效率与功率链", "先判状态，再选公式链", f"填{len(chapter_bank[0][1]['fill'])}/选{len(chapter_bank[0][1]['choice'])}"],
                ["第5章", "振荡平衡条件、同同反、晶体等效", "先判相位，再判幅度", f"填{len(chapter_bank[1][1]['fill'])}/选{len(chapter_bank[1][1]['choice'])}"],
                ["第6章", "线性时变、混频分类、注入方式", "先找乘积项，再看滤波器", f"填{len(chapter_bank[2][1]['fill'])}/选{len(chapter_bank[2][1]['choice'])}"],
                ["第7章", "AM/DSB/SSB、检波、混频失真", "先看边带结构，再看恢复条件", f"填{len(chapter_bank[3][1]['fill'])}/选{len(chapter_bank[3][1]['choice'])}/判{len(chapter_bank[3][1]['judge'])}"],
                ["第8章", "FM/PM、AFC/PLL、鉴频范围", "先分被调变量，再做线性范围判定", f"填{len(chapter_bank[4][1]['fill'])}/选{len(chapter_bank[4][1]['choice'])}/判{len(chapter_bank[4][1]['judge'])}"],
                ["合计", "全章覆盖", "按章节刷题", f"填{total_fill}/选{total_choice}/判{total_judge}"],
            ],
            [1500, 3200, 3100, 2200],
        )
    )

    parts.append(keep_next_heading("二、速背句（PPT高频句）"))
    parts.append(numbered(ppt_points))

    parts.append(keep_next_heading("三、逐题卡：第4-8章高频非大题全覆盖"))
    parts.append(
        callout(
            "覆盖口径",
            "按章节脚本自动收录往年填空/选择/判断卡，并保留母题同构题，确保第4-8章每章都有非大题解析。",
            "FFF7E8",
            "E2B45F",
        )
    )

    for idx, (chapter, cards) in enumerate(chapter_bank, 1):
        chapter_total = len(cards["fill"]) + len(cards["choice"]) + len(cards["judge"])
        parts.append(keep_next_heading(f"三.{idx} {chapter} 非大题卡（{chapter_total}题）", 2))
        parts.append(
            callout(
                f"{chapter}刷题建议",
                "先做填空（定义和公式），再做选择（判别和迁移），最后做判断（辨析易错点）。",
                "F2F8F3",
                "8ABF8A",
            )
        )
        if cards["fill"]:
            parts.append(keep_next_heading("填空题逐题卡", 2))
            for card in cards["fill"]:
                parts.append(qa_block(*card))
        if cards["choice"]:
            parts.append(keep_next_heading("选择题逐题卡", 2))
            for card in cards["choice"]:
                parts.append(qa_block(*card))
        if cards["judge"]:
            parts.append(keep_next_heading("判断题逐题卡", 2))
            for card in cards["judge"]:
                parts.append(qa_block(*card))

    parts.append(keep_next_heading("四、最后压缩：一页通关清单"))
    parts.append(
        table(
            [
                ["链路", "一句话", "对应母题"],
                ["状态链", "先判欠压/临界/过压，再算功率链", "第4章"],
                ["振荡链", "相位先闭合，再检验幅度条件", "第5章"],
                ["搬移链", "先找乘积项，再看滤波器", "第6-7章"],
                ["角调链", "FM/PM先分被调变量", "第8章"],
                ["控制链", "AGC控幅、AFC控频、PLL控相", "第7-8章"],
            ],
            [1800, 5200, 2700],
        )
    )
    parts.append(callout("收尾", "这份速刷册建议你每天刷两轮：第一轮只看题干秒判，第二轮口述“为什么”。能口述出来，考试就稳了。", "F6F9FC", "9DB2C5"))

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
