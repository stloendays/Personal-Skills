"""Original illustrative figure-studio icon pathway style; writes editable SVG.
No external icon assets, no simulated measurements, no author-logo copies.
Adopt the grammar, not the example's scientific claims. Stdlib only."""
from pathlib import Path
from xml.sax.saxutils import escape
import argparse

INK="#253143"; GREEN="#217A48"; BLUE="#285C96"; TEAL="#167B82"; PALE="#D7DDE2"
W,H=1100,796
parts=[]
def svg(s):parts.append(s)
def text(x,y,s,size=19,color=INK,weight=400,anchor="middle"):
    svg(f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')
def rect(x,y,w,h,stroke=INK,fill="white",sw=3,r=0,dash=""):
    svg(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
def path(d,stroke=INK,fill="none",sw=3):
    svg(f'<path d="{d}" stroke="{stroke}" fill="{fill}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')
def circle(x,y,r,fill,stroke=INK,sw=2.6):
    svg(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def arrow(x1,y1,x2,y2,color,kind="selected"):
    # one open-head route family; state also encoded by solid/dashed stroke
    col=color if kind=="selected" else PALE
    svg(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="3.4" stroke-linecap="round"'+(' stroke-dasharray="8 7"' if kind!="selected" else '')+'/>')
    import math
    a=math.atan2(y2-y1,x2-x1)
    p1=(x2-15*math.cos(a-.50),y2-15*math.sin(a-.50))
    p2=(x2-15*math.cos(a+.50),y2-15*math.sin(a+.50))
    path(f'M{p1[0]:.2f},{p1[1]:.2f} L{x2},{y2} L{p2[0]:.2f},{p2[1]:.2f}',col,sw=3.4)
def heading(x,y,w,s,c):
    rect(x,y,w,35,c,"white",2.5,9)
    text(x+w/2,y+24,s,20,c,700)
def rail(y,c,label):
    rect(110,y,950,209,c,"white",2.6)
    svg(f'<g transform="translate(80 {y+104.5}) rotate(-90)">')
    text(0,0,label,19,c,700)
    svg('</g>')
def module(x,y,w):
    rect(x,y,w,178,"#B8C3CE","none",1.8,15,"8 5 2 5")
def icon(name,x,y,scale=1):
    svg(f'<g transform="translate({x} {y}) scale({scale})">')
    if name=="geometry":
        path("M-30,-27 H30 V-10 H11 V10 H30 V27 H-30 V10 H-11 V-10 H-30 Z",fill="#D7E9F1")
        path("M-30,-27 H30 M-30,27 H30",stroke=INK,sw=3)
        path("M-23,-19 H3 M-16,-4 H8 M-4,4 H22",stroke="#3E94AC",sw=2.8)
    elif name=="boundary":
        rect(-25,-26,50,52,INK,"#F1F4F6",2.8,5)
        path("M-23,-24 V24",stroke="#D4794F",sw=5)
        path("M23,-24 V24",stroke="#477DB3",sw=5)
        path("M-10,-2 H10",stroke="#688D9C",sw=2.7)
        path("M5,-7 L12,-2 L5,3",stroke="#688D9C",sw=2.7)
    elif name=="measure":
        rect(-25,-26,50,52,INK,"#F9F4EB",2.7,5)
        path("M-16,15 L-5,4 L4,8 L16,-12",stroke="#B46B38",sw=3.5)
        for a,b in [(-16,15),(-5,4),(4,8),(16,-12)]:circle(a,b,2.8,"white","#B46B38",1.5)
    elif name=="area":
        rect(-27,-22,54,44,INK,"#F8FAFB",2.7,4)
        path("M-17,-14 V14 M0,-14 V14 M17,-14 V14",stroke="#6D9C7A",sw=5)
    elif name=="field":
        path("M-28,-27 H28 V-9 H9 V9 H28 V27 H-28 V9 H-9 V-9 H-28 Z",fill="#E9F3F6")
        for yy in [-20,-12,-3,7,17]:path(f"M-25,{yy} C-7,{yy} -14,0 0,0 C14,0 7,{yy} 25,{yy}",stroke="#237B9E",sw=2)
    elif name=="model":
        rect(-26,-26,52,52,INK,"#F0EDF9",2.7,4)
        path("M-15,-13 H16 M-15,-3 H6 M-15,7 H14 M-15,17 H-1",stroke="#7E60A7",sw=3)
        circle(14,12,6,"#B5DBF1","#3C6994",2)
    elif name=="mesh":
        rect(-27,-25,54,50,INK,"#EEF5F9",2.7,3)
        for x in [-14,0,14]:path(f"M{x},-25 V25",stroke="#5B8CAF",sw=1.7)
        for y in [-13,0,13]:path(f"M-27,{y} H27",stroke="#5B8CAF",sw=1.7)
        path("M-27,-25 L27,25 M-27,0 L0,25 M0,-25 L27,0",stroke="#5B8CAF",sw=1.7)
    elif name=="bounds":
        rect(-26,-24,52,48,INK,"#F2F6F0",2.7,3)
        path("M-17,-12 H17 M-17,12 H17",stroke="#397C48",sw=2.3)
        path("M-6,-12 V12 M6,-12 V12",stroke="#397C48",sw=2.3)
        circle(0,0,5,"#9ACA90","#397C48",2)
    elif name=="rank":
        path("M-29,24 H30 M-29,24 V-25",stroke=INK,sw=2.7)
        rect(-19,7,11,16,INK,"#F1AB70",2)
        rect(-2,-8,11,31,INK,"#91C197",2)
        rect(15,-20,11,43,INK,"#8EBCE1",2)
    elif name=="check":
        circle(0,0,26,"#E5F3E8",INK,2.7)
        path("M-14,0 L-4,10 L15,-12",stroke="#28794A",sw=6)
    elif name=="hold":
        circle(0,0,26,"#F1F3F4",INK,2.7)
        path("M-8,-12 V12 M8,-12 V12",stroke="#697988",sw=6)
    svg('</g>')
def object_(name,x,y,label,c,desc=None):
    icon(name,x,y,.84)
    text(x,y+43,label,18,c,600)
    if desc:text(x,y+63,desc,14,INK)
def start():
    svg(f'<svg xmlns="http://www.w3.org/2000/svg" width="183mm" height="{183*H/W:.4f}mm" viewBox="0 0 {W} {H}" role="img" aria-label="Illustrative scientific workflow style: define transport problem, model and test, make decisions. No data.">')
    svg('<rect width="100%" height="100%" fill="white"/>')
    text(45,35,"Evidence-guided transport workflow",25,INK,700,"start")
    text(45,60,"Original style specimen  ·  conceptual illustration, not research results",15,"#5A6674",400,"start")
    # Layer routing is an illustrative design; physical details are deliberately abstract.
    for y,c,label in [(82,GREEN,"PHYSICAL SYSTEM"),(306,BLUE,"MODEL"),(530,TEAL,"VERIFY & DECIDE")]:
        rail(y,c,label)
        module(124,y+17,445);module(582,y+17,465)
    # physical
    heading(151,90,392,"Define transport inputs",GREEN)
    heading(607,90,414,"Identify possible descriptions",GREEN)
    object_("geometry",203,176,"Geometry",GREEN)
    object_("boundary",343,176,"Boundary data",GREEN)
    object_("measure",485,176,"Reference",GREEN,"if available")
    arrow(245,176,298,176,GREEN);arrow(385,176,440,176,GREEN)
    object_("area",680,174,"Area-based",GREEN)
    object_("field",945,174,"Field-based",GREEN)
    arrow(732,166,889,166,GREEN)
    text(813,147,"compare",15,GREEN,600)
    text(813,246,"Both routes remain candidates",15,INK)
    # model
    heading(151,314,392,"Solve candidate models",BLUE)
    heading(607,314,414,"Test the prediction",BLUE)
    object_("area",207,402,"Reduced model",BLUE)
    object_("model",345,402,"Equation",BLUE)
    object_("field",486,402,"Field model",BLUE)
    arrow(246,401,298,401,BLUE);arrow(388,401,442,401,BLUE)
    object_("mesh",692,400,"Mesh refinement",BLUE)
    object_("bounds",933,400,"Error interval",BLUE)
    arrow(739,398,883,398,BLUE)
    text(812,462,"Do not infer proof from convergence",15,INK)
    # decision, no false claim
    heading(151,538,392,"Rank conditional outcomes",TEAL)
    heading(607,538,414,"Apply the evidence gate",TEAL)
    object_("rank",229,625,"Rank candidates",TEAL)
    object_("bounds",462,625,"Compare intervals",TEAL)
    arrow(280,625,413,625,TEAL)
    icon("bounds",644,625,.68)
    arrow(675,617,815,605,TEAL);arrow(675,635,815,671,TEAL,"unresolved")
    icon("check",851,605,.72);icon("hold",851,671,.72)
    text(893,604,"Separated",17,TEAL,700,"start");text(893,626,"Rank supported",15,INK,400,"start")
    text(893,670,"Overlapping",17,"#657584",700,"start");text(893,692,"Abstain",15,INK,400,"start")
    # layer transitions use same open head system, orthogonal line separated from modules
    for ypos,cc in [(291,GREEN),(515,BLUE)]:
        path(f"M1050,{ypos-13} Q1074,{ypos+2} 1050,{ypos+27}",cc,sw=3.4)
        path(f"M1042,{ypos+15} L1050,{ypos+27} L1062,{ypos+18}",cc,sw=3.4)
    arrow(130,769,181,769,TEAL);text(194,775,"Supported route",16,INK,400,"start")
    arrow(425,769,476,769,TEAL,"unresolved");text(489,775,"Unresolved / not selected",16,INK,400,"start")
    text(1059,775,"Original editable vector",14,"#647483",400,"end")
    svg('</svg>')
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",type=Path,default=Path("icon_pathway_example.svg"))
    a=ap.parse_args();start();a.out.write_text("\n".join(parts),encoding="utf-8")
if __name__=="__main__":main()
