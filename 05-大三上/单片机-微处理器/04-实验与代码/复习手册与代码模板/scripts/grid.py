import sys, os
import pymupdf

# usage: grid.py out_dir cols rows width img1 img2 ...
out, cols, rows, W = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
imgs = sys.argv[5:]
os.makedirs(out, exist_ok=True)
per = cols * rows
for g in range(0, len(imgs), per):
    chunk = imgs[g:g + per]
    pix0 = pymupdf.Pixmap(chunk[0])
    cw = W // cols
    ch = int(cw * pix0.height / pix0.width)
    doc = pymupdf.open()
    page = doc.new_page(width=W, height=ch * rows + 20 * rows)
    for k, f in enumerate(chunk):
        r, c = divmod(k, cols)
        x0, y0 = c * cw, r * (ch + 20)
        page.insert_image(pymupdf.Rect(x0, y0 + 16, x0 + cw, y0 + 16 + ch), filename=f, keep_proportion=True)
        page.insert_text((x0 + 4, y0 + 12), os.path.basename(os.path.dirname(f))[:6] + "/" + os.path.basename(f), fontsize=11, color=(1, 0, 0))
    page.get_pixmap(dpi=72).save(os.path.join(out, "g%03d.png" % (g // per)))
print("done", (len(imgs) + per - 1) // per)
