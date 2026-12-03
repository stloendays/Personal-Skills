# python-pptx recipes that work with WPS

Taken from `ComputeChem\DynSMSI_stage3_units_CH4_20260924\组会_stage3_20260924\build_stage3_deck.py`,
the reference deck builder, where they are in production use.

## Start from a template with no slides

```python
from pptx import Presentation

def new_deck(template):
    prs = Presentation(template)
    while len(prs.slides._sldIdLst):
        rId = prs.slides._sldIdLst[0].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[0]
    return prs
```

## Real page numbers (WPS shows the cached field text)

```python
import copy
from lxml import etree
from pptx.oxml.ns import qn
from pptx.util import Inches

LAYOUT = 1  # the template's "Title and Content"

def sldnum_element(prs):
    for ph in prs.slide_layouts[LAYOUT].placeholders:
        if "SLIDE_NUMBER" in str(ph.placeholder_format.type):
            return ph._element
    raise RuntimeError("template has no slide-number placeholder")

def add_slide(prs, number):
    s = prs.slides.add_slide(prs.slide_layouts[LAYOUT])
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    el = copy.deepcopy(sldnum_element(prs))
    s.shapes._spTree.append(el)
    num = s.shapes[-1]
    num.left, num.top, num.width, num.height = Inches(12.20), Inches(6.85), Inches(0.85), Inches(0.40)
    fld = el.find(".//" + qn("a:fld"))
    fld.find(qn("a:rPr")).set("sz", "1400")
    t = fld.find(qn("a:t"))
    if t is None:
        t = etree.SubElement(fld, qn("a:t"))
    t.text = str(number)          # cached text = real number
    num.text_frame.word_wrap = False
    return s
```

Number slides through one counter. After any insertion or deletion, rebuild
the whole deck, then check the corner of every exported PNG.

## Speaker notes

```python
def notes(slide, en, cn):
    tf = slide.notes_slide.notes_text_frame
    tf.text = en
    tf.add_paragraph().text = cn
```

## Tables with visible grid lines

python-pptx has no border API, so write the four edge lines into each cell's
`a:tcPr`:

```python
from pptx.util import Pt

def _borders(cell, width=Pt(0.75), colour="404040"):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        ln = tcPr.find(qn(tag))
        if ln is not None:
            tcPr.remove(ln)
        ln = etree.SubElement(tcPr, qn(tag), w=str(int(width)), cap="flat", cmpd="sng", algn="ctr")
        sf = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(sf, qn("a:srgbClr"), val=colour)
        etree.SubElement(ln, qn("a:prstDash"), val="solid")
```

Also switch off the template's banding with `tblPr.set("bandRow", "0")` and
`tblPr.set("firstRow", "1")` on `tbl._tbl.tblPr`. Give every body cell a solid
white fill, centre it with `vertical_anchor = MSO_ANCHOR.MIDDLE` and
`PP_ALIGN.CENTER`, and apply `_borders`. The reference `table()` helper does
all of this.

## Check

```powershell
& 'C:\Users\ASUS\.claude\skills\windows-office-toolchain\scripts\Export-Slides.ps1' -Path deck.pptx -OutDir shots -Width 1500
```

Then Read every `shots\slide-NN.png`.
