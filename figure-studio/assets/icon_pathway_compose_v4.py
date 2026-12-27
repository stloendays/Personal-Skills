"""V4 compact paper-style diagram. Original familiar icon sheet composed into
semantic clusters with editable vector labels and arrows. No data is inferred.
Run from any location: python compose.py."""
from pathlib import Path
from xml.sax.saxutils import escape
import base64, math
from PIL import Image
import numpy as np
from scipy.ndimage import label,find_objects
P=Path(__file__).resolve().parent;A=P/'assets'
sheet=Image.open(A/'generated_icon_sheet.png').convert('RGB');W,H=sheet.size
NAMES=['pipe','beaker','gauge','calculator','chart','gears','database','magnifier','balance','checklist','check','stopwatch']
for i,name in enumerate(NAMES):
    row,col=divmod(i,4)
    tile=sheet.crop((round(col*W/4),round(row*H/3),round((col+1)*W/4),round((row+1)*H/3)))
    a=np.asarray(tile);m=a.min(axis=2)<120; lab,num=label(m);sizes=np.bincount(lab.ravel());sizes[0]=0; keep=np.where(sizes>=max(150,sizes.max()*.025))[0];m=np.isin(lab,keep);ys,xs=np.where(m);assert len(xs)>100
    margin=4;tile.crop((max(0,int(xs.min())-margin),max(0,int(ys.min())-margin),min(tile.width,int(xs.max())+margin+1),min(tile.height,int(ys.max())+margin+1))).save(A/(name+'.png'))

BW,BH=1120,792
PHYS='#167342';COMB='#187F88';MATH='#285D9A';INK='#202831';GREY='#C9D1D5'
s=[]
def S(z):s.append(z)
def text(x,y,t,c=INK,size=18,weight=400,anchor='middle'):
    S(f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}" fill="{c}" text-anchor="{anchor}">{escape(t)}</text>')
def rect(x,y,w,h,c,sw=2,r=0,dash=None):
    S(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="white" stroke="{c}" stroke-width="{sw}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
def path(d,c,width=3.1,dash=None,fill='none'):
    S(f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
def arrow(x1,y1,x2,y2,c,unselected=False):
    col=GREY if unselected else c;d='7 5' if unselected else None
    path(f'M{x1},{y1} L{x2},{y2}',col,2.9,d)
    a=math.atan2(y2-y1,x2-x1);r=13;off=.52
    p1=(x2-r*math.cos(a-off),y2-r*math.sin(a-off));p2=(x2-r*math.cos(a+off),y2-r*math.sin(a+off))
    path(f'M{p1[0]:.2f},{p1[1]:.2f} L{x2},{y2} L{p2[0]:.2f},{p2[1]:.2f}',col,2.9)
def curved(x1,y1,x2,y2,c,up=False):
    # Only used for cross-band direction; clear gutter outside panels.
    path(f'M{x1},{y1} Q{x1+37},{(y1+y2)/2} {x2},{y2}',c,4.6)
    # head aligned diagonal down-left/up-left
    a=math.atan2(y2-(y1+y2)/2,x2-(x1+37))
    l=18;o=.50
    p1=(x2-l*math.cos(a-o),y2-l*math.sin(a-o));p2=(x2-l*math.cos(a+o),y2-l*math.sin(a+o))
    path(f'M{p1[0]:.2f},{p1[1]:.2f} L{x2},{y2} L{p2[0]:.2f},{p2[1]:.2f}',c,4.6)
def icon(name,x,y,w=58,h=44):
    fn=A/(name+'.png');im=Image.open(fn);r=min(w/im.width,h/im.height)
    iw,ih=im.width*r,im.height*r;base=base64.b64encode(fn.read_bytes()).decode()
    S(f'<image x="{x-iw/2:.2f}" y="{y-ih/2:.2f}" width="{iw:.2f}" height="{ih:.2f}" href="data:image/png;base64,{base}" xlink:href="data:image/png;base64,{base}"/>')
def obj(name,x,y,label,c,sub=None):
    icon(name,x,y)
    text(x,y+41,label,c,18,400)
    if sub:text(x,y+56,sub,c,15,400)
def header(x,y,w,t,c):
    rect(x,y,w,41,c,2.6,9);text(x+w/2,y+27,t,c,20,700)
def frame(y,c,label,lh,rh):
    rect(100,y,950,225,c,2.7)
    # dash-dot nested module borders and inset headings overlap by design.
    for x in [113,588]:rect(x,y+24,449,190,c,2.05,22,'9 7 2 7')
    header(139,y+6,397,lh,c);header(614,y+6,397,rh,c)
    S(f'<g transform="translate(77 {y+112.5}) rotate(-90)">');text(0,0,label,c,21,700);S('</g>')
def left_rows(y,c,top,bottom):
    xs=[197,337,477]
    for x,(name,l) in zip(xs,top):obj(name,x,y+84,l,c)
    for x,(name,l) in zip(xs,bottom):obj(name,x,y+163,l,c)
def route_obj(name,x,y,label,c):
    obj(name,x,y,label,c)
def main():
    S(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="183mm" height="{183*BH/BW:.4f}mm" viewBox="0 0 {BW} {BH}" role="img" aria-label="Illustrative compact scientific pathway workflow.">')
    S('<rect width="100%" height="100%" fill="white"/>')
    # PHYSICAL layer: inputs and questions rather than fake observed data.
    frame(18,PHYS,"PHYSICAL SCIENCE","Define transport conditions","Identify candidate descriptions")
    left_rows(18,PHYS,[('pipe','Geometry'),('beaker','Material'),('gauge','Boundary')],[('chart','Flux?'),('magnifier','Field?'),('checklist','Accuracy?')])
    route_obj('calculator',661,18+83,'Area-based',PHYS);route_obj('gears',661,18+160,'Field-based',PHYS)
    route_obj('chart',961,18+83,'Flux',PHYS);route_obj('database',961,18+160,'Reference',PHYS)
    arrow(710,101,914,101,PHYS);arrow(710,178,914,178,PHYS)
    arrow(725,110,900,169,PHYS);arrow(725,169,900,110,PHYS)
    # INTEGRATED layer: common symbols carry broad meaning; heading + labels clarify.
    frame(264,COMB,"INTEGRATED MODEL","Compare models and evidence","Apply the decision gate")
    left_rows(264,COMB,[('calculator','Model'),('chart','Prediction'),('magnifier','Reference')],[('checklist','Residual'),('gauge','Uncertainty'),('stopwatch','Runtime')])
    # arrow head at empty gutters; direct separate row routes not ungrounded causality.
    arrow(235,348,291,348,COMB);arrow(375,348,431,348,COMB)
    route_obj('gauge',661,264+83,'Separated',COMB);route_obj('gauge',661,264+160,'Overlapping',COMB)
    route_obj('balance',961,264+83,'Rank',COMB);route_obj('checklist',961,264+160,'Abstain',COMB)
    arrow(710,347,914,347,COMB);arrow(710,424,914,424,COMB)
    arrow(725,356,900,415,COMB,True);arrow(725,415,900,356,COMB,True)
    # MATHEMATICAL layer.
    frame(510,MATH,"MATHEMATICS","Construct a tractable model","Quantify uncertainty")
    left_rows(510,MATH,[('calculator','Equation'),('gears','Solver'),('chart','Prediction')],[('magnifier','Refine'),('gauge','Residual'),('checklist','Verify')])
    arrow(235,594,291,594,MATH);arrow(375,594,431,594,MATH)
    route_obj('calculator',661,510+83,'Reduced',MATH);route_obj('gears',661,510+160,'Detailed',MATH)
    route_obj('gauge',961,510+83,'Error',MATH);route_obj('balance',961,510+160,'Bounds',MATH)
    arrow(710,593,914,593,MATH);arrow(710,670,914,670,MATH);arrow(725,602,900,661,MATH);arrow(725,661,900,602,MATH)
    curved(1041,235,1041,280,PHYS)
    curved(1041,518,1041,474,MATH,True)
    arrow(111,755,165,755,COMB);text(176,761,'Applicable route',COMB,17,400,'start')
    arrow(418,755,472,755,COMB,True);text(483,761,'Inapplicable route',COMB,17,400,'start')
    text(1050,761,'Conceptual style example',INK,15,400,'end')
    S('</svg>')
    (P/'icon_pathway_v4.svg').write_text('\n'.join(s),encoding='utf-8')
if __name__=='__main__':main()
