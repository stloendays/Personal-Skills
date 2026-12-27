"""Assemble model-generated scientific module assets; labels and links remain vector.
Inputs are conceptual illustrations, never measured data/structure. Pillow is used
solely to crop the user's requested separate generated modules for composition.
Run from any directory: python compose.py"""
from pathlib import Path
from xml.sax.saxutils import escape
import base64
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parent
A=P/'assets'
sheet=Image.open(A/'generated_icon_sheet.png').convert('RGB')
W,H=sheet.size
names=['geometry','boundary','measurement','material','equation','field','mesh','interval','comparison']
# Sheet cells have uniform layout; crop to the dark silhouette + a margin.
# No recoloring, removal or retouching of the generated artwork.
for i,name in enumerate(names):
    row,col=divmod(i,3)
    tile=sheet.crop((round(col*W/3),round(row*H/3),round((col+1)*W/3),round((row+1)*H/3)))
    a=np.asarray(tile)
    mask=a.min(axis=2)<120
    ys,xs=np.where(mask)
    assert len(xs)>100
    margin=12
    box=(max(0,int(xs.min())-margin),max(0,int(ys.min())-margin),min(tile.width,int(xs.max())+margin+1),min(tile.height,int(ys.max())+margin+1))
    tile.crop(box).save(A/f'{name}.png')

BW,BH=1200,724
C={"paper":"#FFFFFF","ink":"#27313A","navy":"#23714A","rust":"#275B94","gold":"#775087","line":"#CAD2D9","muted":"#58616B"}
s=[]
def S(v):s.append(v)
def txt(x,y,v,size=18,fill=None,weight=400,anchor='start'):
    S(f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill or C["ink"]}" text-anchor="{anchor}">{escape(v)}</text>')
def line(x1,y1,x2,y2,ink,width=2,dash=None):
    S(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ink}" stroke-width="{width}" stroke-linecap="round"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
def rect(x,y,w,h,fill,stroke='none',sw=0,rx=0):
    S(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def arrow(x1,y,x2,col,dashed=False):
    line(x1,y,x2,y,col,3.5,'7 6' if dashed else None)
    # filled triangular arrowhead consistent across all panels
    S(f'<path d="M{x2},{y} l-15,-7 l0,14 z" fill="{col}"/>')
def icon(name,cx,cy,w=123,h=86):
    im=Image.open(A/f'{name}.png');ratio=min(w/im.width,h/im.height);iw=im.width*ratio;ih=im.height*ratio
    data=base64.b64encode((A/f'{name}.png').read_bytes()).decode()
    S(f'<image x="{cx-iw/2:.2f}" y="{cy-ih/2:.2f}" width="{iw:.2f}" height="{ih:.2f}" href="data:image/png;base64,{data}" xlink:href="data:image/png;base64,{data}"/>')
def group(x,y,subject,desc,name,accent):
    icon(name,x,y+1)
    txt(x,y+57,subject,20,accent,700,'middle')
    txt(x,y+78,desc,15,C['muted'],400,'middle')
def band(y,tag,title,colour,items,note=None):
    # Only the stage margin and heading rule use the domain accent.
    rect(32,y,1136,192,'none',C['line'],1.65,10)
    rect(32,y,7,192,colour,rx=3)
    txt(52,y+26,tag,15,colour,700)
    txt(52,y+56,title,24,colour,700)
    line(52,y+68,248,y+68,colour,1.6)
    centres=[380,700,1010]
    for cx,(name,subject,desc) in zip(centres,items):
        group(cx,y+97,subject,desc,name,colour)
    # narrow vertical prefix rather than generic boxed cards
    if note:
        txt(54,y+112,note[0],17,C['ink'],600)
        txt(54,y+136,note[1],16,C['muted'])
        txt(54,y+159,note[2],16,C['muted'])
    arrow(500,y+97,570,colour)
    arrow(822,y+97,883,colour)
def main():
    S(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" version="1.1" width="183mm" height="{183*BH/BW:.4f}mm" viewBox="0 0 {BW} {BH}" role="img" aria-label="Illustrative scientific workflow showing physics, modelling and verification.">')
    rect(0,0,BW,BH,C['paper'])
    txt(32,36,"From transport physics to defensible decisions",30,C['ink'],700)
    txt(32,60,"Original compact scientific pictograms  •  coherent linework, varied spot colours",16,C['muted'])
    # increase band heights to keep labels inside; use an unobtrusive stage sidebar
    band(72,"01  /  PHYSICS","Define the system",C['navy'],[
        ('geometry','Channel geometry','Constricted domain'),
        ('boundary','Boundary conditions','Prescribed inputs'),
        ('measurement','Reference data','When available')],('Physical inputs','Specify the object','and constraints.'))
    band(274,"02  /  MODEL","Build the description",C['rust'],[
        ('material','Reduced model','Simplified transport'),
        ('equation','Governing model','Balance and closure'),
        ('field','Coupled field','Resolve spatial variation')],('Compare methods','Distinguish reduced','from field models.'))
    band(476,"03  /  VALIDATION","Test the decision",C['gold'],[
        ('mesh','Grid refinement','Numerical evidence'),
        ('interval','Bound the error','Certified when possible'),
        ('comparison','Compare candidates','Rank only if supported')],('Evidence gate','Resolve or retain','uncertainty.'))
    # Stage transitions on the right margin, consistent and simple
    for y,col in [(264,C['navy']),(466,C['rust'])]:
        S(f'<path d="M1147,{y-7} C1179,{y-3} 1181,{y+5} 1147,{y+15}" fill="none" stroke="{col}" stroke-width="3" stroke-linecap="round"/>')
        S(f'<path d="M1147,{y+15} l12,-10 l4,13 z" fill="{col}"/>')
    line(32,689,1168,689,C['line'],1.2)
    txt(32,712,"Conceptual illustrations only · no measured fields or numerical rankings are shown",15,C['muted'])
    txt(1168,712,"FIGURE STYLE SPECIMEN",14,C['navy'],700,'end')
    S('</svg>')
    (P/'icon_pathway_v3.svg').write_text('\n'.join(s),encoding='utf-8')
if __name__=='__main__':main()
