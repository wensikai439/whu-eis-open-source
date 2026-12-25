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


OUT = Path("高频电子线路第8章详细复习讲义_原图增强版_v1.docx")
ASSET_DIR = Path("extracted/ch8_redo_assets")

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
        "fm_chain": ASSET_DIR / "source_exam_fm_indirect_chain.png",
        "pll_block": ASSET_DIR / "source_exam_pll_block.png",
        "afc_short": ASSET_DIR / "source_exam_afc_short_answer.png",
        "true_big": ASSET_DIR / "true_ch8_big_problem_crop.png",
    }
    crop_box(Path("extracted/gaopin_pages/page-74.png"), assets["fm_chain"], (230, 610, 760, 980), scale=1.15)
    crop_box(Path("extracted/gaopin_pages/page-78.png"), assets["pll_block"], (205, 450, 795, 900), scale=1.05)
    crop_box(Path("extracted/gaopin_pages/page-73.png"), assets["afc_short"], (200, 940, 840, 1325), scale=1.1)
    crop_box(Path("extracted/gaopin_pages/page-74.png"), assets["true_big"], (120, 260, 935, 980), scale=1.0)
    return assets


def load_ppt_focus_points() -> list[str]:
    """Read chapter-8 PPT text and pick high-yield statements for quick recall."""
    ppt_files = [
        Path("extracted/8.1调角波的基本特征_pptx.txt"),
        Path("extracted/8.2.1调频电路-直接调频与间接调频_pptx.txt"),
        Path("extracted/8.2.2调频电路-变容二极管直接调频电路_pptx.txt"),
        Path("extracted/8.3.1调频波的解调-限幅鉴频方法概述_pptx.txt"),
        Path("extracted/8.4.1调频波的解调-比例鉴频器_pptx.txt"),
    ]
    existing = [p for p in ppt_files if p.exists()]
    if not existing:
        return [
            "直接调频：调制信号直接控制振荡器参数；间接调频：先积分后调相。",
            "调频主要指标：调频灵敏度、最大频偏、中心频率稳定度。",
            "鉴频线性范围需覆盖最大频偏范围，且鉴频特性尽量线性。",
            "比例鉴频器具有自限幅能力，但调试相对更复杂。",
        ]
    lines: list[str] = []
    for p in existing:
        lines.extend([ln.strip() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()])
    keywords = [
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
    if not points:
        return [
            "直接调频：调制信号直接控制振荡器参数；间接调频：先积分后调相。",
            "调频主要指标：调频灵敏度、最大频偏、中心频率稳定度。",
            "鉴频线性范围需覆盖最大频偏范围，且鉴频特性尽量线性。",
            "比例鉴频器具有自限幅能力，但调试相对更复杂。",
        ]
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
    parts.append(p("高频电子线路 第8章", "Title"))
    parts.append(p("角度调制与解调：母题 + 真题 + 非大题逐题解析（原图增强版）", "Subtitle"))
    parts.append(
        callout(
            "使用说明",
            "本章按你的偏好：先定义新变量，再给母题，再给往年非大题逐题卡，解析突出物理直觉与量纲检查。",
            "FFF7E8",
            "E2B45F",
        )
    )

    parts.append(keep_next_heading("一、本章在考什么（先立总框架）"))
    parts.append(p("第8章核心是“角度信息如何被写入载波，再如何被取回”：调频/调相表达式、直接/间接调频、鉴频特性与线性范围、AFC/PLL闭环频率控制。"))
    parts.append(
        table(
            [
                ["考试语言", "物理本质", "做题动作"],
                ["FM/PM表达式", "瞬时频率或瞬时相位受调制信号控制", "先分清调频还是调相，再写到相位括号里"],
                ["直接/间接调频", "器件参数控制 vs 数学等效变换", "记住“先积分再调相=间接调频”"],
                ["鉴频器特性", "输出电压映射瞬时频偏", "判断线性范围是否覆盖最大频偏"],
                ["AFC/PLL", "反馈环路自动校频锁相", "先写框图，再逐块说明误差信号流向"],
            ],
            [2200, 4200, 4300],
        )
    )

    parts.append(keep_next_heading("一点五、PPT知识点补充（可直接背）"))
    parts.append(
        callout(
            "来源说明",
            "以下句子摘自《7频谱线性搬移电路V10》课件，用于在做题时快速触发“定义 -> 判据 -> 计算”。",
            "FFF7E8",
            "E2B45F",
        )
    )
    parts.append(numbered(ppt_points))

    parts.append(keep_next_heading("二、母题1：FM 与 PM 的互换关系"))
    parts.append(
        callout(
            "核心公式",
            "间接调频：先对调制信号积分，再调相。间接调相：先对调制信号微分，再调频。",
            "F2F8F3",
            "8ABF8A",
        )
    )
    parts.append(
        numbered(
            [
                "调相：uPM(t)=Uc cos(ωct + kp m(t))。",
                "调频：uFM(t)=Uc cos(ωct + kf∫m(t)dt)。",
                "所以“先积分后调相”能实现调频。",
                "量纲检查：相位括号内必须无量纲（rad）。",
            ]
        )
    )

    parts.append(keep_next_heading("三、母题2：直接调频与间接调频的工程权衡"))
    parts.append(
        image_para(
            rid_for[assets["fm_chain"].name],
            assets["fm_chain"],
            5.05,
            "图1  往年题原图：间接调频链路（积分 + 调相 + 倍频 + 混频）",
        )
    )
    parts.append(
        callout(
            "关键判据",
            "直接调频优点是频偏容易做大；间接调频优点是中心频率稳定度高。考试常让你在“频偏大小”与“频稳”之间做取舍解释。",
            "F6F9FC",
            "9DB2C5",
        )
    )

    parts.append(keep_next_heading("四、母题3：鉴频器线性范围与灵敏度"))
    parts.append(
        numbered(
            [
                "鉴频特性：uo 与瞬时频偏Δf的关系。",
                "理想情况下 uo 与 Δf 线性；线性范围必须覆盖 ±Δfmax。",
                "常用判据：2Δf线性范围 > 2Δfmax（最大有效频偏区间）。",
                "鉴频灵敏度本质是“单位频偏引起的输出电压变化率”。",
            ]
        )
    )

    parts.append(keep_next_heading("五、母题4：比例鉴频器与相位鉴频器"))
    parts.append(
        image_para(
            rid_for[assets["pll_block"].name],
            assets["pll_block"],
            5.2,
            "图2  往年题原图：锁相环/自动频率控制框图（与鉴频链路相关）",
        )
    )
    parts.append(
        callout(
            "高观点",
            "比例鉴频器通过“电压比值”输出，具有一定自限幅能力；相位鉴频器灵敏度高但对参数与调整更敏感。",
            "FDF9F3",
            "C9D9A9",
        )
    )

    parts.append(keep_next_heading("六、母题5：AFC/PLL 作为频率控制闭环"))
    parts.append(
        image_para(
            rid_for[assets["afc_short"].name],
            assets["afc_short"],
            5.1,
            "图3  往年简答锚点：AGC/AFC/PLL 功能辨析",
        )
    )
    parts.append(
        numbered(
            [
                "AFC：比较频率误差 -> 产生控制电压 -> 拉回振荡频率。",
                "PLL：比较相位差 -> 低通滤波 -> 控制VCO，直到锁定。",
                "AGC：控制增益稳定输出幅度，不直接校频。",
                "三者最易混，先看“控制目标”是幅度、频率还是相位。",
            ]
        )
    )

    parts.append(keep_next_heading("七、真题锚点：间接调频参数反推"))
    parts.append(
        image_para(
            rid_for[assets["true_big"].name],
            assets["true_big"],
            5.35,
            "图4  往年卷原图：已知中频/最大频偏/调制频率，反推倍频链",
        )
    )
    parts.append(
        numbered(
            [
                "先用频偏缩放规律：倍频N倍，频偏也放大N倍。",
                "混频只平移中心频率，不改变频偏幅度。",
                "把每一级都写成“fc, Δf, mf”的状态表，逐级更新。",
                "量纲检查：fc、Δf都用Hz，mf=Δf/Fm应无量纲。",
            ]
        )
    )

    parts.append(keep_next_heading("八、非大题全覆盖：第8章相关填选判断逐题卡（去表格版）"))
    parts.append(
        callout(
            "覆盖口径",
            "覆盖模拟卷8（page-72）与模拟卷9（page-75/76/77）中第8章相关非大题。",
            "FFF7E8",
            "E2B45F",
        )
    )

    parts.append(keep_next_heading("八点一 填空题逐题卡", 2))
    fill_cards = [
        ("填空1（往年卷9）", "调频波的频偏与调制信号的____成正比，而与调制信号的____无关。", "幅度、频率。", "调频本质是角频率偏移量由调制幅值控制。", "看到“频偏”先想到Δf = kf·Um（在单音线性区）。", "PPT第8章“调频基本特征”", "模拟卷9 第75页 填空5"),
        ("填空2（往年卷9）", "在调相信号中受调制而按线性规律变化的物理量是____；在调频信号中是____。", "Δφ(t)、Δω(t)。", "调相改相位偏移，调频改瞬时角频率偏移。", "先问“谁被调”，再写表达式，不会混。", "PPT第8章“FM/PM区别”", "模拟卷9 第75页 填空8"),
        ("填空3（往年卷9）", "锁相环路由____、____和____组成。", "鉴相器、环路滤波器、压控振荡器。", "这是标准三块：比较、滤波、执行。", "所有PLL题都可用这三块追踪误差信号流向。", "PPT第8章“PLL组成”", "模拟卷9 第75页 填空9"),
        ("填空4（概念强化）", "间接调频可通过“先____后____”实现。", "积分、调相。", "这是 FM/PM 数学关系的直接应用。", "公式是记忆锚：uFM相位项含∫m(t)dt。", "PPT第8.2.1章“间接调频”", "母题8-2.1"),
        ("填空5（概念强化）", "鉴频器理想特性要求输出与____成线性关系。", "输入信号瞬时频偏Δf。", "鉴频是调频逆过程，线性关系才能低失真恢复。", "做设计题先核验线性范围是否覆盖最大频偏。", "PPT第8.3.1章“鉴频特性”", "母题8-3.1"),
        ("填空6（概念强化）", "比例鉴频器输出主要取决于两支路电压的____。", "比值（比例）。", "因此它对幅度扰动有一定抑制能力。", "输出差电压看“比例”而非绝对幅值。", "PPT第8.4.1章“比例鉴频器原理”", "母题8-4.1"),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in fill_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("八点二 选择题逐题卡", 2))
    choice_cards = [
        ("选择1（往年卷8）", "自动频率控制简称：A AGC B AFC C APC D PLL", "B。", "AFC直译就是自动频率控制。", "做缩写题先翻译全称最稳。", "PPT第8章“AFC概念”", "模拟卷8 第72页 选择10"),
        ("选择2（往年卷8）", "若载波 uc(t)=Uc cosωct，调制 ua(t)=Ua sinΩt，则调相波为：A Uc cos(ωct+mp sinΩt) B Uc cos(ωct-mp cosΩt) C Uc(1+mp sinΩt)cosωct D kUcUacosωct sinΩt", "A。", "调相就是把调制信号加在相位括号里。", "角调题先看是不是“cos(ωct+...)”结构。", "PPT第8.1章“调相表达式”", "模拟卷8 第72页 选择13"),
        ("选择3（往年卷8）", "调频与调相共同被调变量是ω(t)和φ(t)，区别在于按调制信号线性变化的物理量是：A ω(t) B φ(t) C Δω(t) D Δφ(t)", "D（对于调相）。", "调相看相位偏移Δφ，调频看频偏Δω。", "把“增量”写出来能避免概念混淆。", "PPT第8.1章“FM/PM比较”", "模拟卷8 第72页 选择14"),
        ("选择4（往年卷9）", "某超外差接收机 fi=465kHz、fc=810kHz，本振频率为：A2085kHz B1740kHz C1275kHz D1075kHz", "C。", "常规高本振时 fL=fc+fi。", "下变频口算模板：本振=射频+中频。", "PPT第8章“超外差频率关系”", "模拟卷9 第76页 选择9"),
        ("选择5（往年卷9）", "关于间接调频法，正确的是：A先微分后调相 B先积分后调相 C先载波积分后调相 D先载波积分后调幅", "B。", "间接调频的核心是“积分后调相”。", "公式记忆比电路记忆更可靠。", "PPT第8.2.1章“间接调频”", "模拟卷9 第77页 选择11"),
        ("选择6（往年卷9）", "鉴频特性曲线的调整内容不包括：A零点调整 B频偏调整 C线性范围调整 D对称性调整", "B。", "鉴频器调的是工作点/对称性/线性，不是去改变信号本身频偏。", "区分“系统参数”与“输入信号参数”。", "PPT第8.3章“鉴频指标与调试”", "模拟卷9 第77页 选择13"),
        ("选择7（往年卷9）", "调频信号 uFM(t)=Uc cos(ωct+mf sinΩt) 经倍频后正确结论是：A中心频率最大频偏和Ω都扩展 B中心频率mf与Ω扩展 C中心频率最大频偏及mf扩展Ω不变 D最大频偏Ω与mf扩展中心频率不变", "C。", "倍频会等比例放大载频与频偏，从而放大mf；调制频率Ω不变。", "这是“时间轴不变”带来的直接结论。", "PPT第8.2章“扩频偏方法与倍频规律”", "模拟卷9 第77页 选择15"),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in choice_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("八点三 判断题逐题卡", 2))
    judge_cards = [
        ("判断1（往年卷9）", "命题：直接调频电路实际上就是一个瞬时频率受调制信号控制的振荡器。", "√。", "直接调频就是直接改振荡器参数。", "把“振荡器参数受控”当成直接调频定义。", "PPT第8.2章“直接调频定义”", "模拟卷9 第78页 判断7"),
        ("判断2（往年卷9）", "命题：混频电路是一种非线性频谱搬移电路。", "√。", "非线性/时变机制生成组合频率，再经滤波实现搬移。", "“非线性”与“可控搬移”并不矛盾。", "PPT第7/8章“频谱搬移机理”", "模拟卷9 第78页 判断9（题意同构）"),
        ("判断3（往年卷9）", "命题：锁相环路属于反馈控制电路，可用于频率合成。", "√。", "PLL本质就是相位误差闭环控制。", "能锁相就能稳频，配合分频器可做频率合成。", "PPT第8章“PLL应用”", "模拟卷9 第78页 判断10"),
        ("判断4（概念强化）", "命题：AGC 与 AFC 的作用完全相同。", "×。", "AGC控增益幅度，AFC控频率偏差。", "先看控制量再判类别：幅度 or 频率。", "PPT第7/8章“反馈控制电路比较”", "综合概念题"),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in judge_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("九、最后压缩：一页通关清单"))
    parts.append(
        table(
            [
                ["链路", "一句话", "对应母题"],
                ["定义链", "先分清调频还是调相，锁定被调变量", "8.1/8.2"],
                ["等效链", "间接调频=积分+调相，间接调相=微分+调频", "8.2.1"],
                ["鉴频链", "看鉴频特性线性范围是否覆盖最大频偏", "8.3"],
                ["控制链", "AGC控幅度，AFC控频率，PLL控相位并稳频", "8.4+综合"],
                ["计算链", "倍频放大fc与Δf，混频平移fc不改Δf", "真题锚点"],
            ],
            [1800, 5200, 2700],
        )
    )
    parts.append(callout("本章收尾", "第8章拿分关键：先写角调表达式，再用闭环控制视角看AFC/PLL，最后用量纲检查兜底。这样计算题与概念题都能稳住。", "F6F9FC", "9DB2C5"))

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
