"""Render Figure 3. Run with Python 3.10+ and reportlab, pypdfium2, Pillow.

Place this script and Fig3_weekly_counts.csv in the same directory, then run
python draw_fig3.py. To use another font installation, pass --font-dir with a
directory containing Arial's arial.ttf and arialbd.ttf files.
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter
from itertools import accumulate
import json
from pathlib import Path
from statistics import median, quantiles
import xml.etree.ElementTree as ET

from PIL import Image
import pypdfium2 as pdfium
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

WIDTH, HEIGHT = 1000, 620
PRINT_WIDTH = 6.35
INK, TEXT, GRID = "#1D2D38", "#3D4E5B", "#DFE5E8"
BLUE, ORANGE = "#23648C", "#A45119"
TINT_BLUE, TINT_ORANGE = "#DCEBF3", "#F4E5D5"
WHITE = "#FFFFFF"
STEM = "Fig3"


def read_counts(filename):
    with filename.open(encoding="utf-8-sig", newline="") as source:
        records = list(csv.DictReader(source))
    columns = [[int(row[key]) for row in records] for key in (
        "week", "new_unique_records", "new_machine_findings",
        "cumulative_new_unique_records")]
    week, unique, findings, total = columns
    if week != list(range(1, 13)) or list(accumulate(unique)) != total:
        raise ValueError("Expected 12 successive replay weeks and correct cumulative counts")
    if min(unique + findings) < 0:
        raise ValueError("Negative count")
    return columns


def number(value):
    return f"{value:.3f}".rstrip("0").rstrip(".")


def make_art(week, unique, findings, total):
    shape = []

    def add(tag, name, attrs, text=None):
        attributes = {"id": name}
        for key, val in attrs.items():
            attributes[key] = number(val) if isinstance(val,(int,float)) else val
        shape.append((tag, attributes, text))

    def text(name, x, y, value, size, color=TEXT, anchor="start", bold=False):
        add("text", name, {"x":x, "y":y, "font-family":"Arial",
                           "font-size":size, "font-weight":"bold" if bold else "normal",
                           "text-anchor":anchor, "fill":color}, value)

    def line(name, x1, y1, x2, y2, color, thickness):
        add("line", name, {"x1":x1, "y1":y1, "x2":x2, "y2":y2,
                          "stroke":color, "stroke-width":thickness})

    def rect(name, x, y, w, h, fill, stroke="none", thickness=0):
        add("rect", name, {"x":x,"y":y,"width":w,"height":h,
                           "fill":fill,"stroke":stroke,"stroke-width":thickness})

    def joined(name, coords, color, dashed=False):
        pairs = " ".join(f"{number(x)},{number(y)}" for x,y in coords)
        attrs = {"points":pairs,"fill":"none","stroke":color,"stroke-width":2.8,
                 "stroke-linejoin":"round"}
        if dashed:
            attrs["stroke-dasharray"]="8 5"
        add("polyline",name,attrs)

    def dot(name, x, y, r, color, fill):
        add("circle",name,{"cx":x, "cy":y, "r":r, "fill":fill,
                           "stroke":color,"stroke-width":1.8})

    def triangle(name,x,y,r,fill):
        corners=[(x,y-r*1.15),(x-r,y+r*.72),(x+r,y+r*.72)]
        add("polygon", name, {"points":" ".join(f"{number(a)},{number(b)}" for a,b in corners),
                             "fill":fill,"stroke":ORANGE,"stroke-width":2,
                             "stroke-linejoin":"round"})

    def yaxis(prefix,x,xend,bottom,top,max_value,ticks):
        yy = lambda val: bottom-(bottom-top)*val/max_value
        for t in ticks:
            y = yy(t)
            line(f"{prefix}-guide-{t}", x,y,xend,y, GRID if t else "#A1AEB6", 1.25 if t else 1.4)
            text(f"{prefix}-ylabel-{t}", x-13,y+6,str(t),18,anchor="end")
        return yy

    def xweek(prefix, coords, y, ticks, xlabel_y):
        for t in ticks:
            x=coords(t)
            line(f"{prefix}-tick-{t}",x,y,x,y+4,"#8797A1",1)
            text(f"{prefix}-xlabel-{t}",x,y+24,str(t),18,anchor="middle")
        text(f"{prefix}-xaxis-title",(coords(1)+coords(12))/2,xlabel_y,
             "Replay week",19,anchor="middle")

    def heading(key,x,y,title):
        text("panel-"+key,x,y,key,25,color=INK,bold=True)
        text("title-"+key,x+38,y,title,25,color=INK,bold=True)

    rect("background",0,0,WIDTH,HEIGHT,WHITE)
    heading("A",14,32,"Weekly additions")
    for x,kind,label,color in [(465,"records","New unique records",BLUE),
                                (715,"findings","Newly extracted findings",ORANGE)]:
        joined("legend-line-"+kind,[(x,26),(x+34,26)],color,kind=="findings")
        if kind=="records":dot("legend-point-"+kind,x+17,26,4.5,BLUE,BLUE)
        else:triangle("legend-point-"+kind,x+17,26,6,WHITE)
        text("legend-"+kind,x+45,32,label,18,color=INK)
    ya=yaxis("A",57,969,255,65,16,[0,4,8,12,16])
    xa=lambda w: 64+(w-1)*898/11
    xweek("A",xa,255,week,307)
    joined("A-series-records",[(xa(w),ya(v)) for w,v in zip(week,unique)],BLUE)
    joined("A-series-findings",[(xa(w),ya(v)) for w,v in zip(week,findings)],ORANGE,True)
    for w,rec,find in zip(week,unique,findings):
        if rec==find:
            # A wider hollow triangle allows the same-week blue point to be seen.
            triangle(f"A-finding-week-{w}",xa(w),ya(find),8.5,WHITE)
            dot(f"A-record-week-{w}",xa(w),ya(rec),3,BLUE,BLUE)
        else:
            dot(f"A-record-week-{w}",xa(w),ya(rec),4.6,BLUE,BLUE)
            triangle(f"A-finding-week-{w}",xa(w),ya(find),6.5,WHITE)
    heading("B",14,367,"Distribution of weekly counts")
    heading("C",521,367,"Cumulative unique records")
    yb=yaxis("B",57,471,547,399,16,[0,4,8,12,16])
    for name,color,tint,values,box_x in [
        ("Unique records",BLUE,TINT_BLUE,unique,135),
        ("Extracted findings",ORANGE,TINT_ORANGE,findings,345)
    ]:
        key="records" if values is unique else "findings"
        q1,mid,q3=quantiles(values,n=4,method="inclusive")
        assert mid==median(values)
        iqr=q3-q1
        lo=min(v for v in values if v>=q1-1.5*iqr)
        hi=max(v for v in values if v<=q3+1.5*iqr)
        line(f"B-{key}-whisker",box_x,yb(lo),box_x,yb(hi),color,2.1)
        for tag,num in [("low",lo),("high",hi)]:
            line(f"B-{key}-cap-{tag}",box_x-11,yb(num),box_x+11,yb(num),color,2.1)
        rect(f"B-{key}-iqr",box_x-21,yb(q3),42,yb(q1)-yb(q3),tint,color,2)
        line(f"B-{key}-median",box_x-21,yb(mid),box_x+21,yb(mid),color,3)
        prev=Counter()
        freq=Counter(values)
        for w,v in zip(week,values):
            x=box_x+62+(prev[v]-(freq[v]-1)/2)*9
            prev[v]+=1
            dot(f"B-{key}-week-{w}",x,yb(v),3.5,color,tint)
        text(f"B-{key}-label",box_x+30,577,name,19,anchor="middle")
    yc=yaxis("C",582,961,547,391,110,[0,25,50,75,100])
    xc=lambda w: 588+(w-1)*350/11
    xweek("C",xc,547,[1,4,8,12],603)
    joined("C-cumulative-series",[(xc(w),yc(v)) for w,v in zip(week,total)],BLUE)
    for w,v in zip(week,total):
        dot(f"C-total-week-{w}",xc(w),yc(v),3.7,BLUE,BLUE)
    text("C-total-label",xc(12)+7,yc(total[-1])-4,str(total[-1]),18,BLUE,bold=True)
    return shape


def write_vector(paths, items, font_dir):
    svg=ET.Element("svg",{"xmlns":"http://www.w3.org/2000/svg","width":f"{PRINT_WIDTH}in",
                         "height":f"{PRINT_WIDTH*HEIGHT/WIDTH:.4f}in",
                         "viewBox":f"0 0 {WIDTH} {HEIGHT}"})
    ET.SubElement(svg,"title").text="Weekly additions and cumulative records in the 12-week historical replay"
    pdfmetrics.registerFont(TTFont("ReplayRegular",str(font_dir/"arial.ttf")))
    pdfmetrics.registerFont(TTFont("ReplayBold",str(font_dir/"arialbd.ttf")))
    k=72*PRINT_WIDTH/WIDTH
    c=canvas.Canvas(str(paths/"Fig3.pdf"),pagesize=(k*WIDTH,k*HEIGHT),pageCompression=1)
    c.setTitle("Historical replay over 12 weeks")
    c.scale(k,k)
    for tag,a,s in items:
        element=ET.SubElement(svg,tag,a)
        if s is not None:element.text=s
        c.saveState()
        f=lambda key:float(a[key])
        stroke=a.get("stroke","none"); fill=a.get("fill","none")
        if stroke!="none":
            c.setStrokeColor(HexColor(stroke));c.setLineWidth(f("stroke-width"))
        if fill!="none":c.setFillColor(HexColor(fill))
        if "stroke-dasharray" in a:c.setDash([float(v) for v in a["stroke-dasharray"].split()])
        if a.get("stroke-linejoin")=="round":c.setLineJoin(1)
        pen=int(stroke!="none"); brush=int(fill!="none")
        if tag=="line":
            c.line(f("x1"),HEIGHT-f("y1"),f("x2"),HEIGHT-f("y2"))
        elif tag=="rect":
            c.rect(f("x"),HEIGHT-f("y")-f("height"),f("width"),f("height"),stroke=pen,fill=brush)
        elif tag=="circle":
            c.circle(f("cx"),HEIGHT-f("cy"),f("r"),stroke=pen,fill=brush)
        elif tag in {"polyline","polygon"}:
            coords=[[float(k) for k in pair.split(",")] for pair in a["points"].split()]
            p=c.beginPath()
            for j,(x,y) in enumerate(coords):
                (p.lineTo if j else p.moveTo)(x,HEIGHT-y)
            if tag=="polygon":p.close()
            c.drawPath(p,stroke=pen,fill=brush)
        elif tag=="text":
            c.setFont("ReplayBold" if a["font-weight"]=="bold" else "ReplayRegular",f("font-size"))
            draw={"start":c.drawString,"middle":c.drawCentredString,"end":c.drawRightString}[a["text-anchor"]]
            draw(f("x"),HEIGHT-f("y"),s)
        c.restoreState()
    ET.indent(svg)
    ET.ElementTree(svg).write(paths/"Fig3.svg",encoding="utf-8",xml_declaration=True)
    c.showPage();c.save()


def render_csv(datafile, output, fonts, review):
    output.mkdir(exist_ok=True,parents=True)
    data=read_counts(datafile)
    items=make_art(*data)
    write_vector(output,items,fonts)
    doc=pdfium.PdfDocument(str(output/"Fig3.pdf"))
    bitmap=doc[0].render(scale=600/72).to_pil().convert("RGB")
    size=(round(PRINT_WIDTH*600),round(PRINT_WIDTH*600*HEIGHT/WIDTH))
    bitmap=bitmap.crop((0,0,*size))
    bitmap.save(output/"Fig3.png",dpi=(600,600))
    if review:
        review.mkdir(exist_ok=True,parents=True)
        bitmap.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS).save(review/"preview.png")
        (review/"scene.json").write_text(json.dumps(dict(w=WIDTH,h=HEIGHT,items=items)),encoding="utf8")
    doc.close()


if __name__=="__main__":
    directory=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv",type=Path,default=directory/"Fig3_weekly_counts.csv")
    parser.add_argument("--output",type=Path,default=directory)
    parser.add_argument("--font-dir",type=Path,default=Path("C:/Windows/Fonts"))
    parser.add_argument("--review",type=Path,help="Optional location for preview and geometry")
    args=parser.parse_args()
    render_csv(args.csv,args.output,args.font_dir,args.review)
