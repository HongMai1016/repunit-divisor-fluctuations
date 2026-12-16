"""Combine the two XeLaTeX editions, preserving vector type and links."""
from io import BytesIO
from pathlib import Path
import sys
import pymupdf as pdf
from reportlab.pdfgen import canvas

folder = Path(sys.argv[1] if len(sys.argv)>1 else ".")
en, zh = [pdf.open(folder / f"Repunit-{lang}.pdf") for lang in ("EN", "ZH")]
if len(en) != len(zh):
    raise ValueError("The two editions must have matching page counts.")
width, height = en[0].rect.width, en[0].rect.height
buf = BytesIO()
c = canvas.Canvas(buf, pagesize=(width*2, height))
c.setLineWidth(.45)
c.setStrokeColorRGB(.79,.81,.83)
c.line(width, 40, width, height-40)
c.showPage()
c.save()
sheet = pdf.open(stream=buf.getvalue(), filetype="pdf")
result = pdf.open()
for i in range(len(en)):
    p = result.new_page(width=2*width, height=height)
    p.show_pdf_page(p.rect,sheet,0)
    for col, src in enumerate((en,zh)):
        rect = pdf.Rect(width*col,0,width*(col+1),height)
        p.show_pdf_page(rect,src,i)
for i,p in enumerate(result):
    for col,src in enumerate((en,zh)):
        for link in src[i].get_links():
            shift = pdf.Matrix(1,0,0,1,col*width,0)
            payload = {"kind":link["kind"],"from":link["from"]*shift}
            if link["kind"]==pdf.LINK_URI:
                payload["uri"] = link["uri"]
            elif link["kind"]==pdf.LINK_NAMED and link.get("page",-1)>=0:
                payload["kind"]=pdf.LINK_GOTO
                payload["page"]=link["page"]
                point=link["to"]
                payload["to"]=pdf.Point(point.x+col*width,height-point.y)
            elif link["kind"]==pdf.LINK_GOTO and link["page"]>=0:
                payload["page"] = link["page"]
                payload["to"] = link["to"]*shift
            else:
                continue
            p.insert_link(payload)
result.set_metadata({"title":"Repunit divisors and densities | 英汉对照"})
result.set_toc([[1,a[1]+"   /   "+b[1],i+1] for i,(a,b) in
                enumerate(zip(en.get_toc(),zh.get_toc())) if i < len(en)])
result.save(folder/"Repunit-Parallel.pdf",garbage=4,deflate=True)
