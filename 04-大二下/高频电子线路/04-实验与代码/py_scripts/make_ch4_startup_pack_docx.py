# -*- coding: utf-8 -*-
from __future__ import annotations

import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape


OUT = Path("高频电子线路_第4章起步冲刺包_v1.docx")

A4_W = 11906
A4_H = 16838
MARGIN = 900
CONTENT_W = A4_W - 2 * MARGIN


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


def build_doc() -> str:
    parts: list[str] = []
    parts.append(p("高频电子线路 第4章起步冲刺包", "Title"))
    parts.append(p("谐振功率放大器｜大题模板 + 小题口述 + 量纲自检", "Subtitle"))
    parts.append(
        callout(
            "适用场景",
            "你现在从第4章开始复习，这份就是“拿来就能练”的专用包，不讲泛泛计划，只讲能得分的动作。",
            "FFF7E8",
            "E2B45F",
        )
    )

    parts.append(keep_next_heading("一、先背这6个变量（必须秒反应）"))
    parts.append(
        table(
            [
                ["符号", "定义式", "单位", "你脑中要出现的图像"],
                ["Vcm", "Vcm=VCC-vCEmin 或 ξVCC", "V", "输出正弦摆幅"],
                ["Icm1", "Icm1=icmax·α1(θc)", "A", "形成基波的有效电流"],
                ["IC0", "IC0=icmax·α0(θc)", "A", "电源提供的平均直流电流"],
                ["Po", "Po=0.5·Vcm·Icm1", "W", "有用射频输出功率"],
                ["PD", "PD=VCC·IC0", "W", "直流输入功率"],
                ["ηc", "ηc=Po/PD", "无量纲", "转化效率"],
            ],
            [1300, 3300, 1000, 3426],
        )
    )

    parts.append(keep_next_heading("二、三道大题模板（直接套）"))
    parts.append(
        callout(
            "模板A：4-10/4-30型功率链",
            "先求Vcm，再求Icm1/IC0，最后Po/PD/ηc/Pc/Rp。任何一步单位不对都停下来重算。",
            "F2F8F3",
            "8ABF8A",
        )
    )
    parts.append(
        numbered(
            [
                "若给gcr，先算 vCEmin=icmax/gcr。",
                "Vcm=VCC-vCEmin 或 Vcm=ξVCC。",
                "Icm1=icmax·α1，IC0=icmax·α0。",
                "Po=0.5VcmIcm1，PD=VCCIC0。",
                "ηc=Po/PD，Pc=PD-Po，Rp=Vcm/Icm1。",
            ]
        )
    )
    parts.append(
        callout(
            "模板B：4-11型状态题",
            "先判状态再判趋势：Rp减小→欠压；Rp增大→过压；临界是分界点。",
            "F2F8F3",
            "8ABF8A",
        )
    )
    parts.append(
        numbered(
            [
                "先写状态迁移（不要先算数值）。",
                "再写Ucm和Po方向（增/减）并给一句物理理由。",
                "必要时用 Po=V²/2R 或 I²R/2 做一致性检查。",
            ]
        )
    )
    parts.append(
        callout(
            "模板C：4-16/4-19型调幅与匹配",
            "调幅先判工作区（过压线性段），匹配先算Rp再算L/C。",
            "F2F8F3",
            "8ABF8A",
        )
    )
    parts.append(
        numbered(
            [
                "集电极调幅写明：线性包络来自Ucm-VCC线性段。",
                "m=1常写VΩm=VCC0/2（按课程口径）。",
                "匹配网络先定Rp（边界条件），再推元件值。",
            ]
        )
    )

    parts.append(keep_next_heading("三、15道口述快问（每题10秒）"))
    qs = [
        "丙类高频功放高效率的物理来源是什么？",
        "为什么第4章允许电流波形失真却仍能输出近似正弦电压？",
        "欠压、临界、过压分别代表什么状态变化？",
        "Po和PD的公式各是什么？量纲怎么验证？",
        "为什么ηc高不代表器件一定安全？",
        "Rp变化为什么会先触发状态变化再触发数值趋势？",
        "集电极调幅为什么常选过压区线性段？",
        "m=1常用关系式是什么？",
        "为什么匹配网络一定先算Rp？",
        "Q值变大对选频能力有什么影响？",
        "临界状态为什么是最常见工程折中点？",
        "第4章题目里最常见的“先后顺序错误”是什么？",
        "看到题目给α0和α1你第一步写什么？",
        "如何用极限思维快速检查Po趋势是否写反？",
        "第4章最后一句总口令是什么？",
    ]
    parts.append(numbered(qs))

    parts.append(keep_next_heading("四、量纲自检表（算完必对）"))
    parts.append(
        table(
            [
                ["式子", "量纲", "错了通常说明什么"],
                ["PD=VCC·IC0", "V·A=W", "IC0写成Icm1或漏平均量"],
                ["Po=0.5·Vcm·Icm1", "V·A=W", "漏掉1/2或峰值/有效值混用"],
                ["Rp=Vcm/Icm1", "V/A=Ω", "电压电流对应频率分量没统一"],
                ["ηc=Po/PD", "无量纲", "分子分母功率定义不一致"],
            ],
            [2600, 1800, 4626],
        )
    )

    parts.append(keep_next_heading("五、今天就能执行的闭环"))
    parts.append(
        numbered(
            [
                "先做第4章选择/填空10题（不看答案）。",
                "再做模板A一题完整计算（写全单位）。",
                "口述快问15题过一遍。",
                "最后把错题回填到《真题母题映射总册》对应母题。",
            ]
        )
    )
    parts.append(callout("收尾口令", "第4章：先判状态，再走能量链，最后做量纲与安全性检查。", "F6F9FC", "9DB2C5"))
    return "".join(parts)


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
  <w:style w:type="paragraph" w:styleId="ListText">
    <w:name w:val="List Text"/><w:basedOn w:val="Normal"/>
    <w:pPr><w:ind w:left="280" w:hanging="220"/><w:spacing w:after="90"/></w:pPr>
  </w:style>
</w:styles>'''


def write_docx(body: str) -> None:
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
    doc_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''
    now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    core = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
 xmlns:dc="http://purl.org/dc/elements/1.1/"
 xmlns:dcterms="http://purl.org/dc/terms/"
 xmlns:dcmitype="http://purl.org/dc/dcmitype/"
 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>高频电子线路第4章起步冲刺包</dc:title>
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


def main() -> None:
    body = build_doc()
    write_docx(body)
    print(OUT.resolve())


if __name__ == "__main__":
    main()

