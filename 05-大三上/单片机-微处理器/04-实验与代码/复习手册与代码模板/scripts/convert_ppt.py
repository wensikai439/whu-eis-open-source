import os, glob
import win32com.client

SRC = r"D:\cxiazai\单片机复习\src"
OUT = r"D:\cxiazai\单片机复习\slides"

app = win32com.client.Dispatch("PowerPoint.Application")
for f in sorted(glob.glob(os.path.join(SRC, "*.ppt"))):
    name = os.path.splitext(os.path.basename(f))[0]
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    try:
        p = app.Presentations.Open(f, True, False, False)
        p.SaveAs(os.path.join(SRC, name + ".pptx"), 24)
        n = 0
        for i in range(1, p.Slides.Count + 1):
            p.Slides(i).Export(os.path.join(d, "s%03d.png" % i), "PNG", 1280, 960)
            n += 1
        p.Close()
        print("OK", name, n, flush=True)
    except Exception as e:
        print("FAIL", name, e, flush=True)
app.Quit()

w = win32com.client.Dispatch("Word.Application")
w.Visible = False
doc = w.Documents.Open(os.path.join(SRC, "单片机系统设计第一讲.doc"), False, True)
doc.SaveAs2(os.path.join(SRC, "单片机系统设计第一讲.docx"), 16)
doc.Close()
w.Quit()
print("doc ok")
