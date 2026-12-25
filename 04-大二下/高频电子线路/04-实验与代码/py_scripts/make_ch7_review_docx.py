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


OUT = Path("高频电子线路第7章详细复习讲义_原图增强版_v2.docx")
ASSET_DIR = Path("extracted/ch7_redo_assets")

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
        "am_spectrum": ASSET_DIR / "source_fig_7_3_spectrum.png",
        "overmod_wave": ASSET_DIR / "source_fig_7_6_overmod.png",
        "gm_wave": ASSET_DIR / "source_fig_7_8_gmwave.png",
        "bridge_mod": ASSET_DIR / "source_fig_7_15_bridge_mod.png",
        "bridge_table": ASSET_DIR / "source_fig_7_27_bridge_table.png",
        "ssb_tx_chain": ASSET_DIR / "source_fig_7_28_ssb_chain.png",
        "true_big": ASSET_DIR / "true_ch7_big_problem_crop.png",
    }
    crop_box(Path("extracted/ch7_solution_pages/page-04.png"), assets["am_spectrum"], (300, 145, 940, 880), scale=1.35)
    crop_box(Path("extracted/ch7_solution_pages/page-06.png"), assets["overmod_wave"], (210, 900, 1030, 1540), scale=1.25)
    crop_box(Path("extracted/ch7_solution_pages/page-08.png"), assets["gm_wave"], (265, 610, 975, 1545), scale=1.2)
    crop_box(Path("extracted/ch7_solution_pages/page-19.png"), assets["bridge_mod"], (180, 135, 1065, 860), scale=1.2)
    crop_box(Path("extracted/ch7_solution_pages/page-28.png"), assets["bridge_table"], (95, 70, 1140, 1170), scale=1.1)
    crop_box(Path("extracted/ch7_solution_pages/page-28.png"), assets["ssb_tx_chain"], (180, 1070, 1115, 1585), scale=1.25)
    crop_box(Path("extracted/gaopin_pages/page-43.png"), assets["true_big"], (110, 430, 940, 1260), scale=1.0)
    return assets


def load_ppt_focus_points() -> list[str]:
    """Read chapter-7 PPT text and pick high-yield statements for quick recall."""
    ppt_text = Path("extracted/7频谱线性搬移电路V10_pptx.txt")
    if not ppt_text.exists():
        return [
            "单音 AM 频谱由载波与上下边带组成，带宽 BW=2Fmax。",
            "低电平调制的主要要求是调制线性。",
            "混频实质是频谱线性搬移，关键是得到两个输入信号乘积项。",
            "DSB/SSB 包络不与调制信号线性对应，必须同步检波。",
        ]
    lines = [ln.strip() for ln in ppt_text.read_text(encoding="utf-8").splitlines() if ln.strip()]
    keywords = [
        "单音调制AM频谱",
        "低电平调制的主要要求是调制线性",
        "混频的实质是频谱的线性搬移",
        "关键是要获得两个输入信号的乘积",
        "混频器的主要技术指标",
        "AM信号的包络与调制信号成线性关系",
        "DSB、SSB的信号包络不与调制信号成线性关系，必须引入同步信号才能检波",
        "包络检波器的惰性失真",
        "包络检波电路的负峰切削失真",
        "乘积型同步检波器",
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
            "单音 AM 频谱由载波与上下边带组成，带宽 BW=2Fmax。",
            "低电平调制的主要要求是调制线性。",
            "混频实质是频谱线性搬移，关键是得到两个输入信号乘积项。",
            "DSB/SSB 包络不与调制信号线性对应，必须同步检波。",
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
    parts.append(p("高频电子线路 第7章", "Title"))
    parts.append(p("振幅调制、解调与混频：母题 + 真题 + 非大题逐题解析（原图增强版）", "Subtitle"))
    parts.append(
        callout(
            "使用说明",
            "本章按你的偏好重做：强调数学物理直觉；非大题不堆图，改为题干提取 + 答案推导 + PPT落点。",
            "FFF7E8",
            "E2B45F",
        )
    )

    parts.append(keep_next_heading("一、本章在考什么（先立总框架）"))
    parts.append(p("第7章核心就是三件事：调幅怎么生成、检波怎么恢复、混频怎么搬移。考试会在表达式、频谱、带宽、失真和功能框图之间来回切换。"))
    parts.append(
        table(
            [
                ["考试语言", "物理本质", "做题动作"],
                ["AM/DSB/SSB", "边带组织方式不同", "先写标准表达式，再画频谱线"],
                ["带宽/调制度", "包络几何关系 + 边带外延", "用 ma 公式和 BW=2Fmax 速算"],
                ["包络/同步检波", "可否直接从包络恢复基带", "AM可包络检波，DSB/SSB必同步检波"],
                ["混频与干扰", "乘法生频 + 滤波选频", "先找乘积项，再判有用中频与寄生通道"],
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

    parts.append(keep_next_heading("二、母题1：AM频谱与带宽"))
    parts.append(
        image_para(
            rid_for[assets["am_spectrum"].name],
            assets["am_spectrum"],
            5.45,
            "图1  题解原图：单音 AM 频谱",
        )
    )
    parts.append(
        numbered(
            [
                "标准式：uAM(t)=Uc(1+ma cosΩt)cosωct。",
                "展开后出现三条主频：ωc、ωc+Ω、ωc-Ω。",
                "AM/DSB 常用带宽：BW=2Fmax。",
                "量纲检查：Fmax 用 Hz，BW 也必须是 Hz。",
            ]
        )
    )

    parts.append(keep_next_heading("三、母题2：过调幅与检波失真"))
    parts.append(
        image_para(
            rid_for[assets["overmod_wave"].name],
            assets["overmod_wave"],
            5.1,
            "图2  题解原图：过调幅与包络失真",
        )
    )
    parts.append(
        callout(
            "关键判据",
            "调制度 ma=(Vmax-Vmin)/(Vmax+Vmin)。ma>1 会出现过调幅，包络翻折；RC 取值不当会引发惰性失真与负峰切削失真。",
            "F6F9FC",
            "9DB2C5",
        )
    )

    parts.append(keep_next_heading("四、母题3：非线性展开与组合频率"))
    parts.append(
        image_para(
            rid_for[assets["gm_wave"].name],
            assets["gm_wave"],
            5.2,
            "图3  题解原图：时变电导模型下的组合频率",
        )
    )
    parts.append(
        numbered(
            [
                "若 i=a0+a1u+a2u^2+a3u^3，多频输入会产生 pω1±qω2±rω3 组合项。",
                "二次项主生二倍频和和差频；三次项主生 2ω1±ω2 等更高阶杂散。",
                "求某分量振幅：先锁定来源项，再读展开系数。",
                "最终结果单位必须回到 A（电流幅值），这是防错锚点。",
            ]
        )
    )

    parts.append(keep_next_heading("五、母题4：平衡调制与混频"))
    parts.append(
        image_para(
            rid_for[assets["bridge_mod"].name],
            assets["bridge_mod"],
            5.2,
            "图4  题解原图：平衡调制/混频结构",
        )
    )
    parts.append(
        callout(
            "高观点",
            "“平衡”不是装饰，而是用结构对称性消掉某些无用项（如本振泄漏/部分偶次项），让滤波器更轻松。",
            "FDF9F3",
            "C9D9A9",
        )
    )
    parts.append(
        image_para(
            rid_for[assets["bridge_table"].name],
            assets["bridge_table"],
            5.2,
            "图5  题解原图：同一电路实现 DSB/SSB/混频/检波的输入-滤波映射",
        )
    )

    parts.append(keep_next_heading("六、母题5：SSB发射机链路"))
    parts.append(
        image_para(
            rid_for[assets["ssb_tx_chain"].name],
            assets["ssb_tx_chain"],
            5.25,
            "图6  题解原图：DSB生成 -> 滤除下边带 -> 上变频",
        )
    )
    parts.append(p("把系统看成“频谱算子串联”：乘法器生新线，滤波器删谱线，混频器搬中心频率。链路题就不会乱。"))

    parts.append(keep_next_heading("七、真题锚点：往年调幅功率与频谱计算"))
    parts.append(
        image_para(
            rid_for[assets["true_big"].name],
            assets["true_big"],
            5.35,
            "图7  往年卷原图：调幅功率与频谱作图综合题",
        )
    )
    parts.append(
        numbered(
            [
                "功率题先分 Pc（载波）和 Pav（总功率），再代调制度。",
                "多音调制时，边带功率按各调制度平方叠加。",
                "频谱图先写表达式，再在ω轴标注载波与边带。",
                "最后做量纲检查：功率单位 W/kW，谱线幅值单位 V。",
            ]
        )
    )

    parts.append(keep_next_heading("八、非大题全覆盖：第7章相关填选判断逐题卡（去表格版）"))
    parts.append(
        callout(
            "覆盖口径",
            "覆盖模拟卷8（page-71/72）与模拟卷9（page-75/76/77）中第7章相关非大题。",
            "FFF7E8",
            "E2B45F",
        )
    )

    parts.append(keep_next_heading("八点一 填空题逐题卡", 2))
    fill_cards = [
        ("填空1（往年卷8）", "调幅的几种方式是____、____、____、____。", "AM、DSB、VSB、SSB。", "这是“边带保留策略”的四种典型形态。", "按“是否有载波、保留几个边带”去记忆最稳。", "PPT第7章“振幅调制分类”", "模拟卷8 第71页 填空1"),
        ("填空2（往年卷8）", "模拟乘法器应用很广，主要可实现____、____和____。", "调幅、同步检波、混频。", "三者都可归到“乘法+滤波”框架。", "遇到乘法器题先想频谱搬移，再想电路名。", "PPT第7章“模拟乘法器应用”", "模拟卷8 第71页 填空4"),
        ("填空3（往年卷8）", "按器件不同，混频器可分为____、____和____。", "二极管混频器、三极管混频器、场效应管混频器。", "器件不同会改变跨导模型和失真谱。", "指标题先判器件，再判增益/噪声/动态范围。", "PPT第7章“混频器分类”", "模拟卷8 第71页 填空5"),
        ("填空4（往年卷9）", "振幅调制/解调/混频等电路共同点是对输入信号进行____，因此属于____电路。", "频率变换、频谱搬移。", "本质是“重新安排频谱位置”。", "把功能翻译成频谱动作，题目迁移会快很多。", "PPT第7章“频谱线性搬移统一观点”", "模拟卷9 第75页 填空4"),
        ("填空5（往年卷9）", "由给定波形读得调幅度应为____。", "0.5。", "读包络极值后直接代 ma 公式。", "几何读数 > 先写长公式，效率更高。", "PPT第7章“AM波形与调制度”", "模拟卷9 第75页 填空6"),
        ("填空6（往年卷9）", "混频器干扰主要有____、____、____和____。", "组合频率干扰、副波道干扰、交调干扰、互调干扰。", "都是无用组合频率落进通带的不同机制。", "干扰题先问：哪类组合项跑进了中频通道。", "PPT第7章“混频失真类型”", "模拟卷9 第75页 填空7"),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in fill_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("八点二 选择题逐题卡", 2))
    choice_cards = [
        ("选择1（往年卷8）", "同步检波器输入 us=UDcosωctcosΩt，恢复载波 ur=Urcos(ωc+Δω)t，输出常见失真为：A振幅 B频率 C相位 D都有", "B。", "本振频偏会直接引入差拍频率。", "同步检波的关键约束是“同频同相”。", "PPT第7章“同步检波条件”", "模拟卷8 第72页 选择7"),
        ("选择2（往年卷8）", "调幅收音机中频信号频率常取：A465kHz B10.7MHz C38MHz D不确定", "A。", "AM 超外差机常用 465kHz 中频。", "记住 AM=465kHz, FM=10.7MHz。", "PPT第7章“中频与混频”", "模拟卷8 第72页 选择8"),
        ("选择3（往年卷8）", "图示具有明显包络变化的波形属于：A VSB B SSB C DSB D AM", "D。", "可直接包络检波的一般是普通 AM。", "DSB-SC 通常无载波包络，不同于普通 AM。", "PPT第7章“AM/DSB波形比较”", "模拟卷8 第72页 选择9"),
        ("选择4（往年卷9）", "如图 a/b/c/d 检波网络中，能完成包络检波的是：A a B b C c D d", "C。", "包络检波至少要有“整流+RC平滑+放电回路”。", "先判拓扑三要素，再看参数。", "PPT第7章“二极管包络检波器”", "模拟卷9 第76页 选择5"),
        ("选择5（往年卷9）", "关于间接调频法正确的是：A先微分后调相 B先积分后调相 C先积分载波后调相 D先积分载波后调幅", "B。", "积分调制信号后进相位调制器，可等效实现调频。", "这是 FM 与 PM 互换实现的经典桥梁。", "PPT第8章“间接调频原理”", "模拟卷9 第77页 选择11"),
        ("选择6（往年卷9）", "调频信号经倍频后，哪项正确：A fc/fmax/Ω扩展 mf不变 B fc/mf/Ω扩展 fmax不变 C fc/fmax/mf扩展 Ω不变 D fmax/Ω/mf扩展 fc不变", "C。", "倍频放大瞬时相位变化速度，频偏和调频指数都会增大。", "时间尺度没变，调制频率 Ω 保持不变。", "PPT第8章“倍频对FM参数影响”", "模拟卷9 第77页 选择15"),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in choice_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("八点三 判断题逐题卡", 2))
    judge_cards = [
        ("判断1（往年卷8）", "命题：双边带（DSB）信号的振幅与调制信号规律成正比。", "√。", "DSB 可看成调制信号乘到载波上的线性结果。", "把 DSB 看作“无载波 AM”很高效。", "PPT第7章“DSB形成机理”", "模拟卷8 第73页 判断6"),
        ("判断2（往年卷9）", "命题：模拟乘法器是非线性器件，因此不能实现频谱线性搬移。", "×。", "乘法器恰恰是调制/解调/混频最常用核心。", "线性搬移说的是频率映射关系，不是器件微分线性。", "PPT第7章“乘法器与频谱搬移”", "模拟卷9 第77页 判断1"),
        ("判断3（往年卷9）", "命题：DSB 调幅波频谱中含载频、上边频、下边频。", "×（针对DSB-SC）。", "DSB-SC 抑制载波，只保留上下边带。", "先分清普通 AM 与抑制载波 DSB。", "PPT第7章“AM与DSB频谱比较”", "模拟卷9 第77页 判断6"),
        ("判断4（概念强化）", "命题：混频输出无法靠滤波选出目标中频。", "×。", "混频正是“乘法生频 + 滤波选频”的组合。", "把功能拆成两步，结论自然清晰。", "PPT第7章“混频器功能与模型”", "母题7-12/7-19同构"),
    ]
    for tag, stem, ans, intuition, high_view, ppt_anchor, source in judge_cards:
        parts.append(qa_block(tag, stem, ans, intuition, high_view, ppt_anchor, source))

    parts.append(keep_next_heading("九、最后压缩：一页通关清单"))
    parts.append(
        table(
            [
                ["链路", "一句话", "对应母题"],
                ["表达式链", "先写标准式，再读载波和边带", "7-1/7-2/7-3"],
                ["带宽链", "AM/DSB 高频考法常用 BW=2Fmax", "7-2/7-14"],
                ["检波链", "AM可包络检波，DSB/SSB必须同步检波", "7-27/7-28"],
                ["混频链", "先找乘积项，再选和频/差频，再滤波", "7-12/7-19"],
                ["失真链", "过调幅看ma，惰性失真看RC，寄生看组合项", "7-5/7-26/7-27"],
            ],
            [1800, 5200, 2700],
        )
    )
    parts.append(callout("本章收尾", "第7章拿分关键：把所有题都翻译成频谱动作。你只要抓住“生频-选频-判失真”三步，题型变化也能稳住。", "F6F9FC", "9DB2C5"))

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
