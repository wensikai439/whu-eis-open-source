import os, glob, sys
from pptx import Presentation
import docx
import pymupdf

SRC = r"D:\cxiazai\单片机复习\src"
OUT = r"D:\cxiazai\单片机复习\text"
IMG = r"D:\cxiazai\单片机复习\docimg"
os.makedirs(OUT, exist_ok=True)
os.makedirs(IMG, exist_ok=True)

def shape_text(sh):
    out = []
    if sh.has_text_frame:
        t = sh.text_frame.text.strip()
        if t:
            out.append(t)
    if getattr(sh, "has_table", False) and sh.has_table:
        for r in sh.table.rows:
            out.append(" | ".join(c.text for c in r.cells))
    if sh.shape_type == 6:  # group
        for s in sh.shapes:
            out += shape_text(s)
    return out

for f in sorted(glob.glob(os.path.join(SRC, "*.pptx"))):
    name = os.path.splitext(os.path.basename(f))[0]
    pr = Presentation(f)
    lines = []
    for i, s in enumerate(pr.slides, 1):
        lines.append("===== slide %d =====" % i)
        for sh in s.shapes:
            lines += shape_text(sh)
        try:
            n = s.notes_slide.notes_text_frame.text.strip()
            if n:
                lines.append("[notes] " + n)
        except Exception:
            pass
    open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8").write("\n".join(lines))
    print("ppt", name, len(pr.slides))

for f in sorted(glob.glob(os.path.join(SRC, "*.docx"))):
    name = os.path.splitext(os.path.basename(f))[0]
    d = docx.Document(f)
    lines = []
    body = d.element.body
    for child in body.iterchildren():
        tag = child.tag.split('}')[1]
        if tag == 'p':
            t = "".join(x.text or "" for x in child.iter() if x.tag.endswith('}t'))
            has_img = any(x.tag.endswith('}blip') for x in child.iter())
            if has_img:
                t += " [IMAGE]"
            lines.append(t)
        elif tag == 'tbl':
            for row in child.iter():
                if row.tag.endswith('}tr'):
                    cells = []
                    for c in row:
                        if c.tag.endswith('}tc'):
                            cells.append("".join(x.text or "" for x in c.iter() if x.tag.endswith('}t')))
                    lines.append(" | ".join(cells))
    open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8").write("\n".join(lines))
    # images
    k = 0
    for rel in d.part.rels.values():
        if "image" in rel.reltype:
            k += 1
            ext = os.path.splitext(rel.target_ref)[1]
            open(os.path.join(IMG, "%s_%02d%s" % (name, k, ext)), "wb").write(rel.target_part.blob)
    print("doc", name, len(lines), "imgs", k)

pdf = pymupdf.open(os.path.join(SRC, "wei-chu-li-qi-fu-xi-bi-ji-yuan-tu-pdf.pdf"))
lines = []
os.makedirs(os.path.join(IMG, "notes"), exist_ok=True)
for i, pg in enumerate(pdf, 1):
    lines.append("===== page %d =====" % i)
    lines.append(pg.get_text())
    pg.get_pixmap(dpi=110).save(os.path.join(IMG, "notes", "p%02d.png" % i))
open(os.path.join(OUT, "notes.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("pdf pages", len(pdf))
