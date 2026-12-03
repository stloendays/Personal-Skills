"""Shared python-pptx primitives. Coordinates are EMU unless documented otherwise."""
import copy
import io
import re
from pathlib import Path
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.util import Emu, Inches, Pt

NAVY = RGBColor(0, 0x35, 0x76)
INK = RGBColor(0x1A, 0x1A, 0x1A)
RED = RGBColor(0xE0, 0, 0)
WHITE = RGBColor(255, 255, 255)
BLACK = RGBColor(0, 0, 0)
MS_RGB = {"Rh": RGBColor(10, 125, 140), "Ce": RGBColor(255, 255, 199), "O": RGBColor(255, 13, 13)}
L0, BW, LAYOUT = Inches(0.53), Inches(12.27), 1


def new_deck(template=None):
    """Use a supplied template, retaining its theme, or a 16:9 deck with the historical Aptos theme."""
    prs = Presentation(str(template)) if template else Presentation()
    while len(prs.slides._sldIdLst):
        rid = prs.slides._sldIdLst[0].rId
        prs.part.drop_rel(rid)
        del prs.slides._sldIdLst[0]
    if template is None:
        prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
        for master in prs.slide_masters:
            part = master.part.part_related_by(RT.THEME)
            theme = etree.fromstring(part.blob)
            theme.find('.//' + qn('a:majorFont') + '/' + qn('a:latin')).set('typeface', 'Aptos Display')
            theme.find('.//' + qn('a:minorFont') + '/' + qn('a:latin')).set('typeface', 'Aptos')
            part._blob = etree.tostring(theme)
    return prs


def add_slide(prs, number=None):
    """Blank content slide with cached, real slide-number field for WPS."""
    s = prs.slides.add_slide(prs.slide_layouts[LAYOUT])
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    el = copy.deepcopy(sldnum_element(prs))
    s.shapes._spTree.append(el)
    num = s.shapes[-1]
    num.left, num.top, num.width, num.height = Inches(12.20), Inches(6.85), Inches(0.85), Inches(0.40)
    fld = el.find('.//' + qn('a:fld'))
    rpr = fld.find(qn('a:rPr'))
    rpr.set('sz', '1400')
    t = fld.find(qn('a:t'))
    if t is None:
        t = etree.SubElement(fld, qn('a:t'))
    t.text = str(number or len(prs.slides))
    num.text_frame.word_wrap = False
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    return s


def renumber(prs):
    for i, slide in enumerate(prs.slides, 1):
        for fld in slide._element.xpath('.//a:fld[@type="slidenum"]'):
            t = fld.find(qn('a:t'))
            if t is None:  # fields edited in WPS/PowerPoint can lose their cached text
                t = etree.SubElement(fld, qn('a:t'))
            t.text = str(i)


def tag(shape, role):
    """Nonvisual metadata, also used for the 10 pt bond-label exception."""
    shape.name = 'deckkit:' + role
    return shape


def bond_label(slide, text, left, top, width=Inches(1)):
    return tag(label(slide, text, left, top, width, size=10, bold=False), 'bond-label')

def sldnum_element(prs):
    for ph in prs.slide_layouts[LAYOUT].placeholders:
        if "SLIDE_NUMBER" in str(ph.placeholder_format.type):
            return ph._element
    raise RuntimeError("template has no slide-number placeholder")


def title(slide, text, size=None):
    box = slide.shapes.add_textbox(Inches(0.21), Inches(0.0), Inches(12.6), Inches(0.78))
    tf = box.text_frame
    tf.word_wrap = True
    r = tf.paragraphs[0].add_run()
    r.text = text
    r.font.size = Pt(size or (32 if len(text) <= 56 else 28))
    r.font.bold = True
    r.font.color.rgb = NAVY
    return box


def para(slide, runs, left, top, width, size=18, align=PP_ALIGN.LEFT, height=0.4, spacing=None):
    """One text box; `runs` = list of paragraphs, each a str or a list of (text, style) with style
    in {"", "b", "r", "rb", "n", "nb"} (bold / red / navy)."""
    b = slide.shapes.add_textbox(left, top, width, Inches(height))
    tf = b.text_frame
    tf.word_wrap = True
    for i, pr in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing:
            p.space_after = Pt(spacing)
        parts = [(pr, "")] if isinstance(pr, str) else pr
        for text, st in parts:
            r = p.add_run()
            r.text = text
            r.font.size = Pt(size)
            r.font.bold = "b" in st
            r.font.color.rgb = RED if "r" in st else (NAVY if "n" in st else INK)
    return b


def label(slide, text, left, top, width=Inches(2.5), size=18, bold=True, align=PP_ALIGN.LEFT, colour=None):
    b = slide.shapes.add_textbox(left, top, width, Inches(0.3))
    tf = b.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = colour or INK
    return b


def source(slide, text, top=Inches(6.42), left=L0, width=Inches(11.5), size=13):
    return para(slide, [[("Source: ", "b"), (text, "")]], left, top, width, size=size)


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


def table(slide, header, rows, widths, top, row_h=0.42, hsize=16, bsize=14, red=(), bold=(),
          left=L0, width=BW, head_h=None, first_bold=True, legacy_header=False):
    """White table with grid lines, all cells centred. red / bold = {(row, col)} in body indices."""
    head_h = head_h or min(max(row_h, 0.40), 0.5)
    shape = slide.shapes.add_table(len(rows) + 1, len(header), left, top, width,
                                   Inches(head_h + row_h * len(rows)))
    tbl = shape.table
    tblPr = tbl._tbl.tblPr
    tblPr.set("bandRow", "0")
    tblPr.set("firstRow", "1")
    total = float(sum(widths))
    for i, w in enumerate(widths):
        tbl.columns[i].width = Emu(int(width * w / total))
    tbl.rows[0].height = Inches(head_h)
    for r_ in list(tbl.rows)[1:]:
        r_.height = Inches(row_h)
    for j, h in enumerate(header):
        c = tbl.cell(0, j)
        c.text = h
        c.fill.solid()
        c.fill.fore_color.rgb = NAVY if legacy_header else WHITE
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.margin_left = c.margin_right = Inches(0.05)
        c.margin_top = c.margin_bottom = Inches(0.02)
        _borders(c)
        for p in c.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            for r in p.runs:
                r.font.size = Pt(hsize)
                r.font.bold = True
                r.font.color.rgb = WHITE if legacy_header else NAVY
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = tbl.cell(i + 1, j)
            c.text = str(val)
            c.fill.solid()
            c.fill.fore_color.rgb = WHITE
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.margin_left = c.margin_right = Inches(0.05)
            c.margin_top = c.margin_bottom = Inches(0.02)
            _borders(c)
            for p in c.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER
                for r in p.runs:
                    r.font.size = Pt(bsize)
                    r.font.bold = (first_bold and j == 0) or (i, j) in bold or (not legacy_header and bool(re.search(r"\d", str(val))))
                    r.font.color.rgb = RED if (i, j) in red else INK
    return Emu(top).inches + head_h + row_h * len(rows)


def pic(slide, path, left, top, w=None, h=None, frame=False):
    if isinstance(path, Path):
        path = str(path)  # python-pptx accepts a str or a file-like object, not a Path
    shp = slide.shapes.add_picture(path, left, top, width=w, height=h)
    if frame:
        shp.line.color.rgb = RGBColor(0x60, 0x60, 0x60)
        shp.line.width = Pt(0.75)
    return shp


def legend(slide, left, top, size=16, only=("Rh", "Ce", "O"), grouped=True):
    first = len(slide.shapes)
    x = left
    for el in only:
        d = Inches(0.20)
        sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, top + Inches(0.04), d, d)
        sh.fill.solid()
        sh.fill.fore_color.rgb = MS_RGB[el]
        sh.line.color.rgb = RGBColor(0x40, 0x40, 0x40)
        sh.line.width = Pt(0.75)
        sh.shadow.inherit = False
        label(slide, el, x + Inches(0.27), top, width=Inches(0.5), size=size, bold=False)
        x += Inches(0.95)
    if grouped:
        return slide.shapes.add_group_shape(list(slide.shapes)[first:])


def notes(slide, en, cn):
    tf = slide.notes_slide.notes_text_frame
    tf.text = en
    p = tf.add_paragraph()
    p.text = cn


def m(x, nd=2, sign=False):
    return (("%+.*f" if sign else "%.*f") % (nd, x)).replace("-", "−")


def incar(folder, filename="INCAR"):
    """Parse assignments, stripping #/! comments and accepting semicolons."""
    out = {}
    for line in (Path(folder) / filename).read_text(encoding="utf-8").splitlines():
        for entry in re.split(r"[#!]", line, maxsplit=1)[0].split(";"):
            if "=" in entry:
                key, value = entry.split("=", 1)
                out[key.strip().upper()] = value.strip()
    return out


def kmesh(folder, filename="KPOINTS"):
    lines = (Path(folder) / filename).read_text(encoding="utf-8").splitlines()
    if len(lines) < 4 or lines[1].strip() != "0" or lines[2][0].lower() not in "gm":
        raise ValueError(f"Expected automatic Gamma/Monkhorst mesh: {folder}/{filename}")
    return " × ".join(lines[3].split()[:3])


def placeholder(slide, box, text, size=16, *, notes=None):
    """Dashed result box; box=(left, top, width, height), in EMU."""
    if notes is not None:
        slide.notes_slide.notes_text_frame.text = "\n".join(notes)
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *box)
    sh.fill.background()
    sh.line.color.rgb = RGBColor(0x40, 0x40, 0x40)
    sh.line.width = Pt(1.25)
    sh.line.dash_style = MSO_LINE.DASH
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, text in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = text
        r.font.size = Pt(size)
        r.font.bold = i == 0
        r.font.color.rgb = INK
    return sh


def lit(slide, entry, base, left, top, w=None, h=None):
    """sources.json picture; >700 kB compressed in memory, never beside source."""
    path = Path(base) / entry["file"]
    if path.stat().st_size > 700_000:
        data = io.BytesIO()
        with Image.open(path) as image:
            image.convert("RGB").save(data, format="JPEG", quality=92, subsampling=0)
        data.seek(0)
        path = data
    return pic(slide, path, left, top, w=w, h=h, frame=True)


class Assets:
    """Meeting-local sources and render manifest, without global paths."""

    def __init__(self, figures, manifest, literature, sources, cache):
        self.figures, self.literature, self.cache = map(Path, (figures, literature, cache))
        self.manifest, self.sources = manifest, sources

    def ms(self, name, view):
        v = self.manifest[name]["views"][view]
        src = self.figures / v["file"]
        dst = (self.cache / v["file"]).with_suffix(".jpg")
        dst.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(src) as image:
            image.convert("RGB").save(dst, quality=92, subsampling=0)
        return str(dst), v["size"][0] / float(v["size"][1])

    def litpic(self, slide, key, left, top, w=None, h=None):
        """Historical crops embedded verbatim for exact migrations."""
        return pic(slide, str(self.literature / self.sources[key]["file"]), left, top, w=w, h=h, frame=True)

    def state(self, slide, name, left, top, front_h, top_w, head, status=None):
        """Historical state footprint, retained for exact migrations."""
        label(slide, head, left, top, width=Inches(6), size=16)
        y = top + Inches(0.36)
        if name in self.manifest:
            f, af = self.ms(name, "front")
            t, _ = self.ms(name, "top")
            pic(slide, f, left, y, h=front_h)
            pic(slide, t, left + int(front_h * af) + Inches(0.12), y, w=top_w)
        else:
            placeholder(slide, (left, y, int(front_h * 0.36) + Inches(0.12) + top_w, front_h), status or "Running")


def shape_box(shape):
    """Absolute unrotated box in EMU, resolving nested group transforms."""
    x, y, w, h = shape.left, shape.top, shape.width, shape.height
    parent = shape._element.getparent()
    while parent is not None and parent.tag == qn('p:grpSp'):
        transform = parent.find(qn('p:grpSpPr') + '/' + qn('a:xfrm'))
        off, ext = transform.find(qn('a:off')), transform.find(qn('a:ext'))
        child_off, child_ext = transform.find(qn('a:chOff')), transform.find(qn('a:chExt'))
        sx, sy = int(ext.get('cx')) / int(child_ext.get('cx')), int(ext.get('cy')) / int(child_ext.get('cy'))
        x = int(off.get('x')) + (x - int(child_off.get('x'))) * sx
        y = int(off.get('y')) + (y - int(child_off.get('y'))) * sy
        w, h = w * sx, h * sy
        parent = parent.getparent()
    return x, y, w, h
