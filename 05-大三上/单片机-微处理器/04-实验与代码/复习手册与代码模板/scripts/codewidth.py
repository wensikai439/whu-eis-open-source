import glob,unicodedata,sys
LIM=int(sys.argv[1]) if len(sys.argv)>1 else 66
def w(s): return sum(2 if unicodedata.east_asian_width(c) in "WFA" and ord(c)>0x2000 else 1 for c in s)
tot=0
for p in sorted(glob.glob(r"D:\cxiazai\单片机复习\md_tpl\*.md")):
    code=False
    for i,l in enumerate(open(p,encoding="utf-8").read().split("\n"),1):
        if l.lstrip().startswith("```"): code=not code; continue
        if code and w(l)>LIM: tot+=1; print("%s:%d [%d] %s"%(p.split("\\")[-1],i,w(l),l))
print("total",tot)
