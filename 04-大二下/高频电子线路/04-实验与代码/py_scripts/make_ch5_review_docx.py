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


OUT = Path("高频电子线路第5章详细复习讲义_原图增强版_v3.docx")
ASSET_DIR = Path("extracted/ch5_redo_assets")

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
        "loop_model": ASSET_DIR / "source_fig_5_5_2_loop_model.png",
        "three_point_judge": ASSET_DIR / "source_fig_5_5_3_three_point_judge.png",
        "c3_range": ASSET_DIR / "source_fig_5_5_8_c3_range.png",
        "xibo_clapp": ASSET_DIR / "source_fig_5_5_11_xibo_clapp.png",
        "crystal_equiv": ASSET_DIR / "source_fig_5_5_12_crystal_equiv.png",
        "wien_stable": ASSET_DIR / "source_fig_5_5_18_wien_stable.png",
        "true_big": ASSET_DIR / "true_ch5_big_problem_crop.png",
    }
    crop_box(Path("extracted/ch5_solution_pages/page-02.png"), assets["loop_model"], (155, 620, 760, 1130), scale=1.45)
    crop_box(Path("extracted/ch5_solution_pages/page-03.png"), assets["three_point_judge"], (150, 350, 785, 780), scale=1.5)
    crop_box(Path("extracted/ch5_solution_pages/page-07.png"), assets["c3_range"], (165, 295, 800, 1005), scale=1.35)
    crop_box(Path("extracted/ch5_solution_pages/page-11.png"), assets["xibo_clapp"], (140, 360, 825, 1270), scale=1.2)
    crop_box(Path("extracted/ch5_solution_pages/page-12.png"), assets["crystal_equiv"], (145, 110, 815, 820), scale=1.35)
    crop_box(Path("extracted/ch5_solution_pages/page-16.png"), assets["wien_stable"], (120, 150, 825, 780), scale=1.35)
    crop_box(Path("extracted/gaopin_pages/page-29.png"), assets["true_big"], (180, 110, 905, 1180), scale=1.0)
    return assets


def load_ppt_focus_points() -> list[str]:
    """Read chapter-5 PPT/summary text and pick high-yield statements."""
    source_files = [
        Path("extracted/5正弦波振荡器_ppt_raw_extract.txt"),
        Path("extracted/2026通信电子线路总复习.txt"),
    ]
    fallback = [
        "振荡器题先分三件事：起振条件、平衡条件、稳定条件。",
        "回路增益写成 T(jω)=Av(jω)Bv(jω)，相位与幅度条件要分开判断。",
        "三端式判别抓“同同反”（两支路同性质、另一支路异性质）。",
        "晶体振荡器的核心价值是高Q与高频稳，先判等效电抗再判可振区。",
        "稳幅本质是非线性负反馈把环路增益从大于1拉回1。",
        "频率题先求谐振频率，再比较振荡频率与可振荡范围是否一致。",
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
        "第 5 章",
        "振荡器",
        "三端式",
        "晶体振荡器",
        "交流等效电路",
        "晶体的作用",
        "起振条件",
        "平衡条件",
        "稳定条件",
        "组成法则",
        "相位判据",
        "谐振频率",
        "振荡频率",
        "5-10",
        "5-13",
        "5-14",
        "5-15",
    ]
    keep_terms = (
        "振荡",
        "三端式",
        "晶体",
        "起振",
        "平衡",
        "稳定",
        "相位",
        "谐振",
        "频率",
        "反馈",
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
    parts.append(p("高频电子线路 第5章", "Title"))
    parts.append(p("正弦波振荡器：母题 + 真题 + 填选逐题解析（原图增强版）", "Subtitle"))
    parts.append(
        callout(
            "使用说明",
            "本章按你的要求：母题用题解经典图讲清思路；填选不放图，逐题卡片化解析，并标注对应PPT知识点。",
            "FFF7E8",
            "E2B45F",
        )
    )

    parts.append(keep_next_heading("一、本章在考什么（先立总框架）"))
    parts.append(p("总复习文件对第5章点名：三端式/晶体振荡器类型、交流等效、晶体作用、组成法则（相位判据）、谐振频率与振荡频率求解。"))
    parts.append(
        table(
            [
                ["考试语言", "物理本质", "做题动作"],
                ["起振条件、平衡条件、稳定条件", "系统从无振到有振再到稳定振幅", "先写T(jω)=AvBv，再分幅度/相位两条线"],
                ["三端式判别", "两个支路同性质、一个支路异性质", "先看每支路在ωosc下呈感/容，再判电容三点或电感三点"],
                ["晶体作用", "高Q选频元件，决定频稳", "先判晶体在该频点等效感或短路，再判能否起振"],
                ["稳幅", "非线性负反馈自动把环路增益拉回1", "明确“起振时增益大、稳态时增益回落”"],
            ],
            [2300, 4200, 4200],
        )
    )

    parts.append(keep_next_heading("一点五、PPT知识点补充（自动抽取 + 提炼）"))
    parts.append(
        callout(
            "来源说明",
            "本节优先读取你课件文本抽取结果，并用第5章母题结构做统一重述，确保课件术语能直接落到做题动作。",
            "FFF7E8",
            "E2B45F",
        )
    )
    parts.append(numbered(ppt_points))
    parts.append(
        callout(
            "用法提示",
            "振荡题先背一条定义句（起振/平衡/稳定），再写T(jω)做相位与幅度双判，最后回到电路拓扑验证。",
            "F2F8F3",
            "8ABF8A",
        )
    )

    parts.append(keep_next_heading("二、核心直觉：振荡就是‘环路借能量自洽’"))
    parts.append(
        image_para(
            rid_for[assets["loop_model"].name],
            assets["loop_model"],
            5.5,
            "图1  题解原图：主网路 + 反馈网络闭环模型（5-5-2）",
        )
    )
    parts.append(p("数学上看是T(jω)=Av(jω)Bv(jω)；物理上看是每绕一圈，信号相位回到原点、幅度能补偿损耗。"))
    parts.append(
        callout(
            "三条件速记",
            "起振：|T|>1；平衡：|T|=1；相位：∠T=2kπ；稳定：在平衡点附近幅度与相位都要有“负斜率恢复”特性。",
            "F2F8F3",
            "8ABF8A",
        )
    )

    parts.append(keep_next_heading("三、变量词典（新变量先定义）"))
    parts.append(
        table(
            [
                ["符号", "定义式", "单位", "直觉解释"],
                ["Av(jω)", "主网络增益", "无量纲", "放大器一圈里负责“放大”那部分"],
                ["Bv(jω)", "反馈系数", "无量纲", "输出有多少被送回输入"],
                ["T(jω)", "T=Av·Bv", "无量纲", "环路增益（回归比）"],
                ["ωosc", "振荡角频率", "rad/s", "系统最终自激频点"],
                ["fosc", "fosc=ωosc/2π", "Hz", "工程常用频率"],
                ["Q0", "谐振回路空载品质因数", "无量纲", "回路尖锐度/选频能力"],
                ["gm", "跨导", "S", "器件把输入电压变成输出电流的能力"],
                ["p", "反馈分压系数", "无量纲", "反馈采样比例"],
                ["R'f、Rfmin", "移相网络所需反馈电阻", "Ω", "保证|T|>1的最小反馈强度"],
            ],
            [1250, 3000, 1100, 3850],
        )
    )

    parts.append(keep_next_heading("四、母题1：三端式判别（5-3 / 5-5 / 5-6）"))
    parts.append(
        image_para(
            rid_for[assets["three_point_judge"].name],
            assets["three_point_judge"],
            5.35,
            "图2  题解原图：多电路能否振荡的判别母图（5-5-3）",
        )
    )
    parts.append(
        numbered(
            [
                "先在候选ω处判每个支路是感性还是容性。",
                "若两支路同号、另一支路异号，可构成三点式；全同或条件矛盾则不振。",
                "再检查正反馈极性是否成立（同名端、耦合方向、反相/同相级数）。",
                "最后确认回路有频率稳定斜率，避免“能起振但不稳”。",
            ]
        )
    )

    parts.append(keep_next_heading("五、母题2：电容三点式频率与起振范围（5-10 / 5-11 / 5-12）"))
    parts.append(
        image_para(
            rid_for[assets["c3_range"].name],
            assets["c3_range"],
            5.25,
            "图3  题解原图：5-5-8与5-5-8a，起振频率范围与条件联立",
        )
    )
    parts.append(
        callout(
            "做题主链",
            "先由等效电容/电感求ω范围，再把器件跨导条件gm > (1/p)g'L'' + pgi代入，最后交集才是可振荡频带。",
        )
    )
    parts.append(
        numbered(
            [
                "电容三点式先求反馈系数p（常见p=C1/(C1+C'2)）。",
                "由Q0与Rp关系把负载折算到集电极端。",
                "把起振条件改写成对g'L''或Rp的约束。",
                "再与ωmin~ωmax联立，得到真实“能起振”的频率区间。",
            ]
        )
    )

    parts.append(keep_next_heading("六、母题3：西勒/克拉泼电路与稳频（5-13 / 5-14）"))
    parts.append(
        image_para(
            rid_for[assets["xibo_clapp"].name],
            assets["xibo_clapp"],
            5.2,
            "图4  题解原图：西勒/克拉泼电路及等效图（5-5-11, 5-5-11a）",
        )
    )
    parts.append(p("这类题最容易丢分在“元件角色没分清”。先划分：振荡回路元件、偏置元件、隔直/旁路元件，再做频率计算。"))
    parts.append(
        callout(
            "稳频高观点",
            "频稳来自高Q与弱耦合：高Q给频率“陡峭参考”，弱耦合/缓冲级减少外部负载把参考点拉偏。",
            "F6F9FC",
            "9DB2C5",
        )
    )

    parts.append(keep_next_heading("七、母题4：晶体振荡器等效判别（5-15 / 5-16 / 5-18）"))
    parts.append(
        image_para(
            rid_for[assets["crystal_equiv"].name],
            assets["crystal_equiv"],
            5.3,
            "图5  题解原图：晶体等效与反馈系数计算（5-5-12/12a）",
        )
    )
    parts.append(
        numbered(
            [
                "先判晶体在目标频点等效为感性还是短路元件。",
                "再判断与外围LC组合后是否满足三端式相位判据。",
                "若题目改晶体标称频率，先比对回路谐振频点是否落在可振区。",
                "最后给稳频措施：晶体高Q + 缓冲隔离 + 稳压 + 温度补偿。",
            ]
        )
    )

    parts.append(keep_next_heading("八、母题5：文氏桥稳幅与RC移相（5-21 / 5-22）"))
    parts.append(
        image_para(
            rid_for[assets["wien_stable"].name],
            assets["wien_stable"],
            5.2,
            "图6  题解原图：文氏桥稳幅与RC移相网络（5-5-18, 5-5-19）",
        )
    )
    parts.append(
        callout(
            "稳幅直觉",
            "灯泡/二极管本质是“振幅越大，等效负反馈越强”，把环路增益自动拉回1；因此振荡不会无限增大。",
            "FDF9F3",
            "C9D9A9",
        )
    )

    parts.append(keep_next_heading("九、真题锚点：往年大题中的第5章电路综合"))
    parts.append(
        image_para(
            rid_for[assets["true_big"].name],
            assets["true_big"],
            5.55,
            "图7  往年卷截图：振荡电路综合题（含振荡类型判断与频率计算）",
        )
    )
    parts.append(
        numbered(
            [
                "先做交流等效，把电源、旁路、隔直处理干净。",
                "再判电路类型（电容三点/电感三点/变压器耦合/RC移相/文氏桥/晶体）。",
                "写起振条件，再写频率公式，最后代数值。",
                "若题里改元件值，优先判断“还能不能起振”，再算“振荡在多少”。",
            ]
        )
    )

    parts.append(keep_next_heading("十、非大题全覆盖：第5章往年填选逐题卡（去表格版）"))
    parts.append(
        callout(
            "覆盖口径",
            "本节以可读往年卷原题为主：模拟卷8（page-71）+ 模拟卷1（page-42/43），并补题解母题5-10/5-15/5-18/5-22的高频拆分小问。",
            "FFF7E8",
            "E2B45F",
        )
    )

    parts.append(keep_next_heading("十点一 填空题逐题卡（第5章相关）", 2))
    fill_cards = [
        (
            "填空1（往年卷8）",
            "反馈式振荡器的振荡平衡条件、三点式振荡器判别法分别是什么？",
            "平衡条件：Σφ=2nπ且Uf=Ui；三点式判据：两支路电抗性质相同，另一支路相反。",
            "前者回答“能不能持续振”，后者回答“这个拓扑能不能形成正反馈”。",
            "把“环路条件”与“电路拓扑条件”分层处理，能显著减少混淆。",
            "PPT第5章“振荡三条件 + 三点式组成法则”",
            "模拟卷8 第1页 填空2",
        ),
        (
            "填空2（往年卷1）",
            "产生较高频/较低频/高稳定度信号时，振荡器类型如何选？",
            "高频优先LC振荡器；低频优先RC振荡器；高稳定度优先石英晶体振荡器。",
            "本质是Q值与实现复杂度的折中：频率越高越需要高Q与寄生可控。",
            "这题可按“Q值需求阶梯”记忆：RC < LC < 晶体。",
            "PPT第5章“LC/RC/晶体振荡器适用场景”",
            "模拟卷1 第42页 填空8",
        ),
        (
            "填空3（往年卷1）",
            "三点式振荡器的基本类型有哪些？",
            "电容三点式与电感三点式。",
            "分类依据不是晶体管极性，而是三支路在工作频点的等效电抗分布。",
            "把电路等效成“三支路相位网络”后，类型判断会变成几何关系题。",
            "PPT第5章“三点式分类”",
            "模拟卷1 第42页 填空9",
        ),
        (
            "填空4（往年卷1）",
            "反馈式正弦波振荡器由哪三部分组成？",
            "放大部分、选频网络、反馈网络。",
            "放大负责补能，选频负责定频，反馈负责闭环。",
            "这是控制论结构：增益环节 + 频率选择环节 + 回输环节。",
            "PPT第5章“反馈振荡器结构框图”",
            "模拟卷1 第42页 填空11",
        ),
        (
            "填空5（母题5-18）",
            "若把原本可振晶体换成1MHz，电路可能不起振的根本原因是什么？",
            "目标频点下回路呈感性，不满足三端式相位平衡组成法则。",
            "是否起振先看相位闭合，不是先看元件“还能用”。",
            "把晶体频率替换题统一转成“等效感容 + 相位判据”两步题。",
            "PPT第5章“晶体等效与可振区判别”",
            "题解5-18",
        ),
        (
            "填空6（母题5-22）",
            "RC移相振荡器为什么总要“移相网络180° + 放大器180°”？",
            "因为闭环自激要求总相位为360°（2kπ）。",
            "相位条件是振荡成立的硬约束，幅度条件是振荡维持的能量约束。",
            "把相位当“几何闭合条件”，把幅度当“能量闭合条件”。",
            "PPT第5章“RC移相振荡器相位平衡”",
            "题解5-22",
        ),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in fill_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("十点二 选择题逐题卡（第5章相关）", 2))
    choice_cards = [
        (
            "选择1（往年卷8）",
            "振荡器与放大器的核心区别是：A振荡器比放大器电源电压高 B振荡器比放大器失真小 C振荡器无需外加激励信号，放大器需外加激励 D相反",
            "C。",
            "振荡器把噪声/扰动当“种子”自举，放大器必须依赖外部输入。",
            "从系统角度看，振荡器是“自治系统”，放大器是“受迫系统”。",
            "PPT第5章“振荡器与放大器区别”",
            "模拟卷8 第1页 选择1",
        ),
        (
            "选择2（往年卷1）",
            "串联型石英晶振中，石英谐振器等效为：A电容 B电阻 C电感 D短路线",
            "D（短路线）。",
            "串联谐振点处阻抗最小，近似短路。",
            "晶体题先判工作点在串联谐振还是并联谐振附近，再定等效模型。",
            "PPT第5章“晶体等效阻抗随频率变化”",
            "模拟卷1 第43页 选择4",
        ),
        (
            "选择3（往年卷1）",
            "反馈式正弦波振荡器平衡条件应选：A AF=1且φA+φF=2nπ B AF>1且相位=2nπ C AF<1且相位=2nπ D AF=1且相位=nπ",
            "A。",
            "平衡点要求每圈“既不增也不减”，同时相位闭合。",
            "把|T|与∠T写成两个独立约束再联立，是最稳的答题策略。",
            "PPT第5章“巴克豪森条件”",
            "模拟卷1 第43页 选择7",
        ),
        (
            "选择4（题解5-5-3）",
            "三点式判别中若三支路在工作频点同为容性，结论是：A电容三点可振 B电感三点可振 C一般不可振 D必过激",
            "C。",
            "不满足“两同一异”的拓扑条件，反馈相位无法闭合。",
            "振荡拓扑题先判支路电抗符号，再判是否满足组成法则。",
            "PPT第5章“三点式组成法则”",
            "题解5-5-3/5-5-5",
        ),
        (
            "选择5（题解5-4）",
            "若环路相位条件满足但|T|<1，则振荡将：A增强 B衰减 C恒定 D不确定",
            "B。",
            "每绕一圈净损耗为正，振幅必然指数衰减。",
            "把振幅演化写成An+1=|T|·An，一眼可见|T|<1时收敛到0。",
            "PPT第5章“起振条件与幅度演化”",
            "题解5-1/5-4",
        ),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in choice_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("十点三 判断题逐题卡（第5章相关）", 2))
    judge_cards = [
        (
            "判断1（往年卷8）",
            "命题：放大器必须同时满足相位平衡和振幅条件才能产生自激振荡。",
            "√。",
            "相位决定是否同向叠加，幅度决定能否补偿损耗。",
            "振荡条件本质是“双约束联立”。",
            "PPT第5章“巴克豪森条件”",
            "模拟卷8 第73页 判断3",
        ),
        (
            "判断2（概念强化）",
            "命题：三点式振荡器三个支路在工作频率处都呈同种电抗性质也可以稳定振荡。",
            "×。",
            "不满足“两同一异”，反馈相位一般闭合不了。",
            "先判支路电抗符号，是三点式题最稳动作。",
            "PPT第5章“三点式组成法则”",
            "题解5-5-3同构",
        ),
        (
            "判断3（概念强化）",
            "命题：石英晶体振荡器通常比LC振荡器具有更高的频率稳定度。",
            "√。",
            "晶体高Q、等效参数稳定，温漂和负载牵引更小。",
            "“高Q→强选频→高稳频”是核心逻辑链。",
            "PPT第5章“晶体振荡器优势”",
            "第5章总复习要点同构",
        ),
        (
            "判断4（概念强化）",
            "命题：|T|>1 是振荡器稳定工作在恒定幅度时的必要条件。",
            "×。",
            "恒幅稳态要求|T|=1；|T|>1对应起振增长阶段。",
            "把“起振条件”和“平衡条件”分开记可避免高频误判。",
            "PPT第5章“起振/平衡/稳定”",
            "题解5-1/5-4同构",
        ),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in judge_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("十一、最后压缩：一页通关清单"))
    parts.append(
        table(
            [
                ["链路", "一句话", "对应母题"],
                ["判据链", "先相位后幅度，再看稳定性负斜率", "5-4、5-9、5-22"],
                ["类型链", "先判支路感容，再判三点式类别", "5-3、5-5、5-6"],
                ["频率链", "先等效参数，再代振荡频率公式", "5-8、5-10、5-11"],
                ["晶体链", "先判晶体等效，再判可振区和稳频措施", "5-15、5-16、5-18"],
                ["稳幅链", "非线性负反馈把|T|拉回1", "5-21"],
            ],
            [1800, 5200, 2700],
        )
    )
    parts.append(callout("本章收尾", "第5章拿分关键是“会判别、会等效、会联立条件”。先判能否振，再算振多快。", "F6F9FC", "9DB2C5"))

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
