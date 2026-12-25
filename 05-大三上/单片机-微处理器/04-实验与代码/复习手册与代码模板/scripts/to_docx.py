import os
import win32com.client

ROOT = r"D:\cxiazai\单片机复习"
if os.environ.get("BUILD_SET") == "tpl":
    SRC = os.path.join(ROOT, "build_tpl_linked.html")
    OUT = os.path.join(ROOT, "单片机程序模板与语法详解.docx")
else:
    SRC = os.path.join(ROOT, "build_linked.html")
    OUT = os.path.join(ROOT, "单片机历年题详解.docx")

w = win32com.client.DispatchEx("Word.Application")
w.Visible = False
w.DisplayAlerts = 0
try:
    doc = w.Documents.Open(SRC, False, True)
    # switch to print layout & A4 with moderate margins
    ps = doc.PageSetup
    ps.PaperSize = 7          # wdPaperA4
    ps.TopMargin = ps.BottomMargin = 56
    ps.LeftMargin = ps.RightMargin = 56
    # embed linked pictures
    n_link = 0
    for shp in list(doc.InlineShapes):
        lf = shp.LinkFormat
        if lf is not None:
            try:
                lf.SavePictureWithDocument = True
                lf.BreakLink()
                n_link += 1
            except Exception:
                pass
    for f in list(doc.Fields):
        try:
            if f.Type == 67:  # wdFieldIncludePicture
                f.LinkFormat.SavePictureWithDocument = True
                f.LinkFormat.BreakLink()
                n_link += 1
        except Exception:
            pass
    doc.SaveAs2(OUT, 16)      # wdFormatXMLDocument
    print("shapes", doc.InlineShapes.Count, "embedded", n_link)
    doc.Close(False)
finally:
    w.Quit()
