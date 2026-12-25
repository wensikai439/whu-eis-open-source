import os, re, base64
import markdown

ROOT = r"D:\cxiazai\单片机复习"
if os.environ.get("BUILD_SET") == "tpl":
    MD = os.path.join(ROOT, "md_tpl")
    PARTS = ["t0_front.md", "t1_syntax.md", "t2_patterns.md", "t3_soft.md", "t4_hard.md", "t5_read.md"]
    OUT_HTML = os.path.join(ROOT, "单片机程序模板与语法详解.html")
    OUT_HTML_LINKED = os.path.join(ROOT, "build_tpl_linked.html")
    TITLE = "单片机程序模板与语法详解"
else:
    MD = os.path.join(ROOT, "md")
    PARTS = ["00_front.md", "2020.md", "2021.md", "2022.md", "2024.md", "2025.md"]
    OUT_HTML = os.path.join(ROOT, "单片机历年题详解.html")          # self-contained (base64 images)
    OUT_HTML_LINKED = os.path.join(ROOT, "build_linked.html")       # for Word import
    TITLE = "单片机历年期末题 · 整理与详解"

text = "\n\n".join(open(os.path.join(MD, p), encoding="utf-8").read() for p in PARTS)

# collect headings for TOC (h1 + h2)
body = markdown.markdown(text, extensions=["tables", "fenced_code", "toc", "sane_lists"],
                         extension_configs={"toc": {"toc_depth": "1-2"}})
md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists"],
                       extension_configs={"toc": {"toc_depth": "1-2"}})
body = md.convert(text)
toc = md.toc

# wrap figure: <p><img ...></p> followed by <p><em>caption</em></p>
body = re.sub(r'<p><img alt="([^"]*)" src="([^"]+)" /></p>\s*<p><em>(.*?)</em></p>',
              r'<p class="fig" align="center"><img alt="\1" src="\2"/></p><p class="cap" align="center">\3</p>', body, flags=re.S)

missing = [s for s in re.findall(r'src="([^"]+)"', body) if not os.path.exists(os.path.join(ROOT, s))]
if missing:
    raise SystemExit("missing images: %s" % missing)

CSS = """
body{font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif;max-width:900px;margin:0 auto;padding:24px 28px;line-height:1.75;color:#222;font-size:15px}
h1{border-bottom:3px solid #1f5fa8;padding-bottom:6px;color:#1f5fa8;margin-top:48px;page-break-before:always}
h1:first-of-type{page-break-before:avoid;margin-top:0}
h2{border-left:5px solid #1f5fa8;padding-left:10px;margin-top:34px;color:#123}
h3{margin-top:26px;color:#7a2e00;background:#fff4e8;padding:6px 10px;border-radius:4px}
pre{background:#f6f8fa;border:1px solid #dde3ea;border-radius:6px;padding:10px 12px;overflow-x:auto;font-size:13px;line-height:1.5;page-break-inside:avoid}
code{font-family:Consolas,"Courier New","Microsoft YaHei",monospace}
p code,li code,td code{background:#eef2f6;padding:1px 4px;border-radius:3px}
table{border-collapse:collapse;margin:12px 0;width:100%;font-size:14px;page-break-inside:avoid}
th,td{border:1px solid #c8d0da;padding:6px 8px;vertical-align:top}
th{background:#e9f0f8}
blockquote{border-left:4px solid #4a9b5f;background:#f1f8f3;margin:14px 0;padding:6px 14px;color:#244}
p.fig{text-align:center;margin:14px 0 2px;page-break-after:avoid}
p.fig img{max-width:88%;max-height:560px;border:1px solid #ccd;box-shadow:0 1px 4px rgba(0,0,0,.12)}
p.cap{text-align:center;font-size:13px;color:#555;margin:0 0 14px}
.toc{background:#f7f9fc;border:1px solid #dfe6ee;padding:10px 20px;border-radius:6px}
.toc ul{margin:2px 0}
"""

def page(b, title=TITLE):
    return ("<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'><title>%s</title>"
            "<style>%s</style></head><body>%s</body></html>") % (title, CSS, b)

toc_block = "<div class='toc'><b>目录</b>" + toc.replace('<div class="toc">', '').rsplit('</div>', 1)[0] + "</div>"
first_h1_end = body.find("</h1>") + 5
full = body[:first_h1_end] + toc_block + body[first_h1_end:]

from PIL import Image
def sized(m):
    src=m.group(2)
    w,h=Image.open(os.path.join(ROOT,src)).size
    tw=min(540,w); th=int(h*tw/w)
    if th>520: th=520; tw=int(w*th/h)
    return '<img alt="%s" src="%s" width="%d" height="%d"/>' % (m.group(1),src,tw,th)
word=re.sub(r'<img alt="([^"]*)" src="([^"]+)"/>',sized,full)
with open(OUT_HTML_LINKED, "w", encoding="utf-8") as f:
    f.write(page(word))

def embed(m):
    p = os.path.join(ROOT, m.group(1))
    data = base64.b64encode(open(p, "rb").read()).decode()
    return 'src="data:image/png;base64,%s"' % data
if os.environ.get("BUILD_SELFCONTAINED"):
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(page(re.sub(r'src="(figs/[^"]+)"', embed, full)))
print("ok", len(full), "images:", len(re.findall(r'<img', full)))
