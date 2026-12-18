import base64
import html
import sys

from pptx import Presentation

SRC, OUT = sys.argv[1], sys.argv[2]
E = 12700

STYLE = {
    ("Title", 0): "font-size:116px;font-weight:700;display:flex;align-items:flex-end",
    ("Title", 21): "font-size:55px;font-weight:700",
    ("Title", 1): "font-size:36px;font-weight:700",
    ("Section", 0): "font-size:116px;display:flex;align-items:center;justify-content:center;text-align:center",
    ("Title Only", 0): "font-size:85px;font-weight:700",
    ("Title Only", 1): "font-size:55px;font-weight:700",
    ("Agenda", 0): "font-size:85px;font-weight:700",
    ("Agenda", 1): "font-size:55px;font-weight:700",
    ("Agenda", 21): "font-size:55px",
    ("Statement", 1): "font-size:116px;display:flex;align-items:center;justify-content:center;text-align:center",
    ("Big Fact", 1): "font-size:250px;font-weight:700;display:flex;align-items:flex-end;justify-content:center",
    ("Big Fact", 21): "font-size:55px;font-weight:700;text-align:center",
}
FOOT = "font-size:24px;color:#5e5e5e;display:flex;align-items:flex-end"

prs = Presentation(SRC)
out = ["<!doctype html><meta charset=utf-8><style>@page{size:1920px 1080px;margin:0}"
       "body{margin:0;font-family:'Liberation Sans',Helvetica,Arial,sans-serif;color:#000}"
       ".s{position:relative;width:1920px;height:1080px;overflow:hidden;page-break-after:always;background:#fff}"
       ".b{position:absolute;line-height:1.2;letter-spacing:-1px}.b p{margin:0;min-height:1.2em}</style>"]
for slide in prs.slides:
    lay = slide.slide_layout.name
    out.append("<div class=s>")
    for sh in slide.shapes:
        box = f"left:{sh.left / E}px;top:{sh.top / E}px;width:{sh.width / E}px;height:{sh.height / E}px"
        if sh.shape_type == 13:
            data = base64.b64encode(sh.image.blob).decode()
            out.append(f"<img class=b style='{box}' src='data:image/png;base64,{data}'>")
            continue
        if not sh.has_text_frame:
            continue
        st = STYLE.get((lay, sh.placeholder_format.idx), "") if sh.is_placeholder else FOOT
        paras = "".join(f"<p>{html.escape(p.text)}</p>" for p in sh.text_frame.paragraphs)
        out.append(f"<div class=b style='{box};{st}'><div>{paras}</div></div>")
    out.append("</div>")
open(OUT, "w").write("".join(out))
