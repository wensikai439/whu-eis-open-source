# -*- coding: utf-8 -*-
from __future__ import annotations

import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape


OUT = Path("高频电子线路_大题母题精讲与真题同构_4-8章_v1.docx")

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


def mother_block(
    tag: str,
    frame: str,
    known_to_ask: str,
    formula_chain: list[str],
    scoring_points: list[str],
    pitfalls: list[str],
    true_anchor: str,
    ppt_anchor: str,
) -> str:
    parts: list[str] = []
    parts.append(p_runs([r(tag, bold=True, color="1F4E79"), r(f" ｜真题锚点：{true_anchor}", color="5E6D7A")], "QAHeader"))
    parts.append(p_runs([r("题型框架：", bold=True, color="355D7A"), r(frame)], "QABody"))
    parts.append(p_runs([r("已知→所求：", bold=True, color="355D7A"), r(known_to_ask)], "QABody"))
    parts.append(p_runs([r("公式链：", bold=True, color="355D7A"), r(" → ".join(formula_chain))], "QABody"))
    parts.append(p_runs([r("评分点：", bold=True, color="1D6F2E"), r("；".join(scoring_points), color="1D6F2E")], "QABody"))
    parts.append(p_runs([r("易错点：", bold=True, color="C05325"), r("；".join(pitfalls), color="C05325")], "QABody"))
    parts.append(p_runs([r("PPT落点：", bold=True, color="7A5B1F"), r(ppt_anchor)], "QABody"))
    return "".join(parts)


def build_doc() -> str:
    parts: list[str] = []
    parts.append(p("高频电子线路 大题母题精讲总册", "Title"))
    parts.append(p("第4-8章｜母题-真题同构-评分点-易错点（冲刺版）", "Subtitle"))
    parts.append(
        callout(
            "使用方式",
            "每个母题都按“题型框架→公式链→评分点→易错点”组织。你做往年大题时先找同构母题再写答案。",
            "FFF7E8",
            "E2B45F",
        )
    )

    parts.append(keep_next_heading("一、总览：大题怎么拿分"))
    parts.append(
        table(
            [
                ["动作", "你要做什么", "得分价值"],
                ["1. 定模型", "先判是功放/振荡/搬移/角调哪一类", "防止全题方向错"],
                ["2. 画链路", "把已知量按母题公式链串起来", "拿计算过程分"],
                ["3. 写定义", "关键术语用PPT定义句收口", "拿概念表达分"],
                ["4. 做检查", "量纲检查 + 参数趋势检查", "避免最后结果被扣大分"],
            ],
            [1300, 4800, 2926],
        )
    )

    parts.append(keep_next_heading("二、第4章母题（谐振功率放大器）"))
    parts.append(
        mother_block(
            "母题4-A：功率效率主链（4-10/4-30）",
            "已知 VCC、icmax、分解系数α0/α1、导通角或vCEmin，求Po/PD/ηc/Pc/Rp。",
            "已知：VCC, icmax, α0, α1, ξ或vCEmin；所求：Po, PD, ηc, Pc, Rp。",
            ["vCEmin=icmax/gcr（若给gcr）", "Vcm=VCC-vCEmin或ξVCC", "Icm1=icmax·α1", "IC0=icmax·α0", "Po=0.5VcmIcm1", "PD=VCCIC0", "ηc=Po/PD", "Pc=PD-Po", "Rp=Vcm/Icm1"],
            ["写出Icm1和IC0分解关系", "Po/PD表达式正确", "效率与管耗都算出", "单位完整"],
            ["把Po写成Vcm·Icm1漏掉1/2", "IC0与Icm1混用", "只算效率不算管耗安全性"],
            "2014-2015A卷第3题同构；卷8/卷1对应计算小问",
            "PPT第4章“功率与效率定义、导通角与效率”",
        )
    )
    parts.append(
        mother_block(
            "母题4-B：状态判别与趋势（4-11）",
            "围绕Rp变化判断欠压/临界/过压及Ucm/Po趋势。",
            "已知：原状态+Rp变化方向；所求：新状态与关键量变化。",
            ["先判状态迁移：Rp小→欠压，Rp大→过压", "再判Ucm与Po趋势（结合Po=V²/2R或I²R/2）"],
            ["状态判别正确", "趋势判断给出物理理由"],
            ["先算数值后判状态", "趋势和状态逻辑矛盾"],
            "卷8填空3、选择4；卷1填空10同构",
            "PPT第4章“负载特性曲线（欠压/临界/过压）”",
        )
    )
    parts.append(
        mother_block(
            "母题4-C：集电极调幅（4-16）",
            "判断调幅工作区与线性条件，写出m=1设计关系。",
            "已知：调制方式与静态点位置；所求：线性区与调制度条件。",
            ["判工作区：过压区线性段", "写包络线性条件", "m=1常见设计：VΩm=VCC0/2"],
            ["说明为什么选该工作区", "写出m条件或等价关系"],
            ["把超调制与线性调幅混淆", "只记公式不说物理意义"],
            "卷8相关调幅选择同构；4-16习题原型",
            "PPT第4章“集电极调幅特性曲线”",
        )
    )

    parts.append(keep_next_heading("三、第5章母题（正弦波振荡器）"))
    parts.append(
        mother_block(
            "母题5-A：振荡三条件+同同反",
            "判电路能否起振，给出相位与幅度条件。",
            "已知：拓扑与支路感容性质；所求：能否振荡、条件表达式。",
            ["相位条件：∠T=2kπ", "幅度条件：起振|T|>1、稳态|T|=1", "三点式组成：两同一异"],
            ["先判相位再判幅度", "把起振与平衡分开写"],
            ["把|T|>1当成稳态条件", "同同反判据写反"],
            "卷8填空2/选择1；卷1选择7同构",
            "PPT第5章“巴克豪森条件、三点式组成法则”",
        )
    )
    parts.append(
        mother_block(
            "母题5-B：晶体等效与可振区（5-15/5-18）",
            "在指定频点判晶体等效（感/容/短路）并判断可振。",
            "已知：晶体参数或频点关系；所求：等效模型、是否满足振荡条件。",
            ["先判频点在串联谐振/并联谐振附近", "再写等效阻抗性质", "联立三条件判可振"],
            ["等效模型判断正确", "结论与条件一致"],
            ["忽略频点先后顺序", "等效结果与相位判据冲突"],
            "卷1选择4与章节习题5-15/5-18同构",
            "PPT第5章“晶体等效阻抗-频率曲线”",
        )
    )

    parts.append(keep_next_heading("四、第6章母题（频谱线性搬移）"))
    parts.append(
        mother_block(
            "母题6-A：乘法生和差频（6-7）",
            "由时变跨导/非线性乘法求输出关键频率。",
            "已知：u_s(t)与本振项；所求：输出频谱主分量。",
            ["写乘法核心：u_o∝u_s·g(t)", "用三角恒等式展开", "读出ωs±ωL", "结合滤波器保留目标分量"],
            ["给出和差频来源", "能说明滤波后留下什么"],
            ["只写结果不写乘法来源", "忽略滤波器作用"],
            "卷1填空7、选择6、选择10同构",
            "PPT第6章“线性时变分析法、频谱搬移机理”",
        )
    )
    parts.append(
        mother_block(
            "母题6-B：平衡混频器优势（6-9）",
            "比较单端/平衡结构在泄漏与杂散上的差异。",
            "已知：混频拓扑；所求：为什么选平衡及性能收益。",
            ["先讲对称性相消机制", "再讲本振泄漏与偶次项抑制", "最后落到系统指标（隔离度/动态范围）"],
            ["结构-频谱因果关系清楚", "指标术语使用准确"],
            ["把平衡优势写成“只增益更大”", "不提抑制机制"],
            "卷1选择10与第7章平衡混频题同构",
            "PPT第6章“平衡混频器优势与注入方式”",
        )
    )

    parts.append(keep_next_heading("五、第7章母题（调幅/检波/混频）"))
    parts.append(
        mother_block(
            "母题7-A：AM频谱与调制度（7-2/7-3）",
            "由波形或表达式求ma、边带与带宽。",
            "已知：Vmax/Vmin或表达式；所求：ma、谱线、BW。",
            ["ma=(Vmax-Vmin)/(Vmax+Vmin)", "普通AM含载波+上下边带", "BW=2fm"],
            ["ma公式正确", "频谱结构写全", "带宽结论准确"],
            ["把DSB-SC当普通AM", "ma计算分子分母写反"],
            "卷8填空1、卷9填空6同构",
            "PPT第7章“AM频谱与调制度定义”",
        )
    )
    parts.append(
        mother_block(
            "母题7-B：检波/同步检波失真判断（7-27/7-28）",
            "辨认检波拓扑并分析失真来源。",
            "已知：检波电路或同步条件；所求：是否可恢复、失真类型。",
            ["包络检波三要素：整流+RC平滑+放电回路", "同步检波关键：同频同相", "频偏→差拍失真"],
            ["能辨认电路功能", "失真来源解释到位"],
            ["只记结论不说条件", "同步条件漏写相位项"],
            "卷8选择7、卷9选择5同构",
            "PPT第7章“包络检波与同步检波条件”",
        )
    )

    parts.append(keep_next_heading("六、第8章母题（角调与鉴频）"))
    parts.append(
        mother_block(
            "母题8-A：FM/PM表达式与参数变化",
            "区分FM/PM被调变量，分析倍频/混频后参数变化。",
            "已知：角调表达式或链路；所求：Δf、mf、Ω、fc变化规律。",
            ["FM看Δω(t)，PM看Δφ(t)", "间接调频=积分后调相", "倍频：fc与Δf同比增大，Ω不变，mf增大"],
            ["区分变量准确", "参数变化结论完整"],
            ["把Ω也按倍频放大", "FM/PM增量变量混淆"],
            "卷8选择13/14；卷9选择11/15同构",
            "PPT第8章“FM/PM比较、间接调频、倍频规律”",
        )
    )
    parts.append(
        mother_block(
            "母题8-B：鉴频与PLL应用",
            "判断鉴频线性范围、PLL功能与控制对象。",
            "已知：鉴频器特性或控制电路；所求：能否低失真恢复、是否可频率合成。",
            ["鉴频线性范围需覆盖最大频偏", "AFC控频、AGC控幅、PLL控相", "PLL+分频可频率合成"],
            ["控制对象写对", "能把线性范围和失真关联"],
            ["把AFC/AGC混写", "只写“可用”不写依据"],
            "卷8选择10；卷9选择13、判断10同构",
            "PPT第8章“鉴频特性、AFC与PLL”",
        )
    )

    parts.append(keep_next_heading("七、闭卷模板（大题作答格式）"))
    parts.append(
        table(
            [
                ["作答段", "建议写法（可直接套）"],
                ["1. 模型判断", "“本题属于第X章Y类母题，核心是……（一句话）”"],
                ["2. 已知与所求", "“已知：……；求：……”（统一符号）"],
                ["3. 公式链", "按母题顺序写 3-6 步，不跳步，每步带单位"],
                ["4. 结果与物理解释", "“因此……；该结果符合……趋势/边界条件”"],
                ["5. 术语收口", "最后用PPT定义句结束，拿概念分"],
            ],
            [1800, 7226],
        )
    )
    parts.append(callout("收尾", "你把这本和“自测题库”联用：先做大题，再回母题对照改错，一周内提分会很快。", "F6F9FC", "9DB2C5"))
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
  <dc:title>高频电子线路大题母题精讲总册</dc:title>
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

