"""Vector plot for the two editions. Run next to global.csv."""
from pathlib import Path
import csv
import reportlab
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

home=Path(__file__).resolve().parent
with (home/"global.csv").open(encoding="ascii") as f:
    rows=list(csv.DictReader(f))
values=[(int(row["n"]),(float(row["new_lower"])+float(row["new_upper"]))/2) for row in rows]
fonts=Path(reportlab.__file__).resolve().parent/"fonts"
pdfmetrics.registerFont(TTFont("Plot",(fonts/"Vera.ttf").as_posix()))
pdfmetrics.registerFont(TTFont("Slant",(fonts/"VeraIt.ttf").as_posix()))
c=canvas.Canvas(str(home.parent/"src"/"series.pdf"),pagesize=(436,150),invariant=1,initialFontName="Plot")
c.setTitle("Scaled densities for indices 33 to 162")
def point(n,q):
    return 25+395*(n-33)/129,21+11.65*q
def label(x,y,v,color="#374657",align="center",font="Plot",size=8):
    c.setFont(font,size)
    c.setFillColor(HexColor(color))
    {"center":c.drawCentredString,"left":c.drawString,"right":c.drawRightString}[align](x,y,v)
for y in (2,4,6,8,10):
    a,b=point(33,y)
    c.setStrokeColor(HexColor("#D9DFE2"));c.setLineWidth(.45)
    c.line(a,b,420,b)
    label(a-7,b-3,str(y),align="right")
for x in (33,50,70,90,110,130,150,162):
    a,b=point(x,0)
    label(a,6,str(x))
label(434,6,"n",font="Slant")
bottom=point(33,8/35)[1]
c.setStrokeColor(HexColor("#A45F25"));c.setLineWidth(.75)
c.line(25,bottom,420,bottom)
label(22,bottom-2.8,"8/35",color="#874718",align="right")
for x,y in values:
    u,v=point(x,y)
    color="#19556B" if x not in (135,139) else "#A0491F"
    c.setLineWidth(.75);c.setStrokeColor(HexColor("#83A8B3"));c.line(u,bottom,u,v)
    c.setFillColor(HexColor(color));c.circle(u,v,2.1 if x in (135,139) else 1.32,stroke=0,fill=1)
label(point(135,0)[0]-8,point(135,values[102][1])[1]-7,"(135, 9.6181)",align="right",color="#753A1E",size=8.5)
c.showPage()
c.save()

# Use the same vector figure for the README preview.
import pymupdf as pdf
with pdf.open(home.parent/"src"/"series.pdf") as doc:
    doc[0].get_pixmap(matrix=pdf.Matrix(3.5,3.5),alpha=False).save(home.parent/"figures"/"density.png")
