import os, glob
from pptx import Presentation

SRC = r"D:\cxiazai\单片机复习\src"
out = []
for f in sorted(glob.glob(os.path.join(SRC, "*.pptx"))):
    name = os.path.splitext(os.path.basename(f))[0]
    pr = Presentation(f)
    out.append("######## " + name)
    for i, s in enumerate(pr.slides, 1):
        pics = 0; shapes = 0; texts = []
        def walk(shs):
            global pics, shapes
            for sh in shs:
                if sh.shape_type == 6:
                    walk(sh.shapes)
                    continue
                if sh.shape_type == 13:
                    pics_l.append(1)
                shapes_l.append(1)
                if sh.has_text_frame and sh.text_frame.text.strip():
                    texts.append(sh.text_frame.text.strip().replace("\n", " ")[:50])
        pics_l = []; shapes_l = []
        walk(s.shapes)
        t = " / ".join(texts)[:110]
        out.append("%3d pic=%d sh=%2d | %s" % (i, len(pics_l), len(shapes_l), t))
open(r"D:\cxiazai\单片机复习\text\slide_index.txt", "w", encoding="utf-8").write("\n".join(out))
print("ok")
