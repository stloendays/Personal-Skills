"""Content-oriented slide constructors. Public geometry uses inches."""
import io
import re
from pathlib import Path
from PIL import Image
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches
from . import core as c


def _start(prs, heading, notes):
    if not heading or re.search(r'[\u3400-\u9fff]', heading):
        raise ValueError('Supply an English slide title')
    if not isinstance(notes, (tuple, list)) or len(notes) != 2 or not all(notes):
        raise ValueError('notes must be (English paragraph, Chinese paragraph)')
    slide = c.add_slide(prs)
    c.tag(c.title(slide, heading), 'title')
    c.notes(slide, *notes)
    return slide


def _conclude(slide, text, size, top=6.25, kind='figure'):
    if not text:
        raise ValueError('Supply a concluding sentence (use a placeholder for unfinished results)')
    return c.tag(c.para(slide, [text], c.L0, Inches(top), c.BW, size=size, height=0.55), kind + '-conclusion')


def title_slide(prs, heading, subtitle, author, date, *, notes):
    s = _start(prs, heading, notes)
    s.shapes[-1]._element.getparent().remove(s.shapes[-1]._element)
    for text, y, size, style in [('Group meeting', 1.6, 40, 'nb'), (heading, 2.5, 30, 'n'),
                                  (subtitle, 3.5, 22, ''), (author + '\n' + date, 4.6, 20, '')]:
        c.para(s, [[(line, style)] for line in text.split('\n')], 0, Inches(y), prs.slide_width,
               size=size, align=PP_ALIGN.CENTER, height=0.9)
    return s


def section_slide(prs, heading, conclusion, *, notes):
    s = _start(prs, heading, notes)
    c.tag(c.label(s, heading, c.L0, Inches(2.8), c.BW, size=20, colour=c.NAVY), 'section')
    _conclude(s, conclusion, 20)
    return s


def table_slide(prs, heading, header, rows, conclusion, *, notes, widths=None,
                under_table=None, highlight=None, bold=(), top=1.05, row_h=0.46):
    """highlight=(unique row label, header name); one red cell, white grid."""
    if not header or not rows or any(len(row) != len(header) for row in rows):
        raise ValueError('Table rows must match the nonempty header')
    if widths is not None and (len(widths) != len(header) or min(widths) <= 0):
        raise ValueError('Supply one positive width weight per column')
    if top + max(row_h, 0.4) + row_h * len(rows) > (5.35 if under_table else 5.8):
        raise ValueError('Table is too tall. Split its content across slides')
    red = set()
    if highlight is not None:
        candidates = [i for i, row in enumerate(rows) if row[0] == highlight[0]]
        if len(candidates) != 1 or highlight[1] not in header:
            raise ValueError('Highlight must identify a unique row label and header')
        red.add((candidates[0], header.index(highlight[1])))
    s = _start(prs, heading, notes)
    end = c.table(s, header, rows, widths or [1] * len(header), Inches(top), row_h=row_h,
                  hsize=16, bsize=14, red=red, bold=set(bold) | red)
    if under_table:
        c.para(s, [under_table], c.L0, Inches(end + 0.12), c.BW, size=16, height=0.45)
    _conclude(s, conclusion, 16, kind='table')
    return s


def figure_slide(prs, heading, images, conclusion, *, notes):
    """images=[{'path': ..., 'label': 'front view'}, ...], 1–4 fitted images."""
    if not 1 <= len(images) <= 4 or any(not Path(v['path']).is_file() for v in images):
        raise ValueError('Supply 1–4 existing images')
    s = _start(prs, heading, notes)
    cols, rows = (1, 1) if len(images) == 1 else (2, (len(images) + 1) // 2)
    cw, ch = 12.27 / cols, 5.0 / rows
    for i, item in enumerate(images):
        x, y = 0.53 + (i % cols) * cw, 0.95 + (i // cols) * ch
        c.tag(c.label(s, item['label'], Inches(x), Inches(y), Inches(cw), size=20,
                      align=PP_ALIGN.CENTER), 'view-label')
        with Image.open(item['path']) as image:
            ratio = image.width / image.height
        h = min(ch - 0.55, (cw - 0.2) / ratio)
        w = h * ratio
        c.pic(s, str(item['path']), Inches(x + (cw - w) / 2), Inches(y + 0.42), w=Inches(w), h=Inches(h))
    _conclude(s, conclusion, 22)
    return s


def states_slide(prs, heading, states, conclusion, *, notes):
    """states=[{label, front, top, status}]; absent views get dashed placeholders."""
    if not 1 <= len(states) <= 4:
        raise ValueError('Supply 1–4 states')
    for state in states:
        if not state.get('label') or not state.get('status'):
            raise ValueError('Every state needs label and status')
        for view in ('front', 'top'):
            if state.get(view) and not Path(state[view]).is_file():
                raise ValueError(f'Missing {view} image: {state[view]}')
    s = _start(prs, heading, notes)
    cols = min(len(states), 2)
    nr = (len(states) + cols - 1) // cols
    cw, ch = 12.27 / cols, 5.05 / nr
    for i, state in enumerate(states):
        x, y = 0.53 + i % cols * cw, 0.95 + i // cols * ch
        c.label(s, state['label'] + ' [' + state['status'] + ']', Inches(x), Inches(y), Inches(cw), size=16)
        for j, view in enumerate(('front', 'top')):
            vx, vw = x + j * cw / 2, cw / 2 - 0.15
            c.tag(c.label(s, view + ' view', Inches(vx), Inches(y + 0.35), Inches(vw), size=20), 'view-label')
            box = tuple(map(Inches, (vx, y + 0.77, vw, ch - 0.95)))
            if not state.get(view):
                c.placeholder(s, box, state['status'])
            else:
                with Image.open(state[view]) as image:
                    ratio = image.width / image.height
                h = min(ch - 0.95, vw / ratio)
                c.pic(s, str(state[view]), box[0], box[1], h=Inches(h))
    _conclude(s, conclusion, 22)
    return s


def param_slide(prs, inputs, energy_used, *, notes):
    """inputs maps phase name to {folder, incar='INCAR', kpoints='KPOINTS'}.

    Phase names: Relaxation, Final single point, gas-phase reference.
    A phase can instead contain a mapping of model label -> folder specification.
    """
    phases = ['Relaxation', 'Final single point', 'gas-phase reference']
    if not inputs or set(inputs) - set(phases):
        raise ValueError('Use the documented phase names')
    data = {}
    for phase, spec in inputs.items():
        models = {'': spec} if 'folder' in spec else spec
        data[phase] = [(label, c.incar(v['folder'], v.get('incar', 'INCAR')),
                        c.kmesh(v['folder'], v.get('kpoints', 'KPOINTS'))) for label, v in models.items()]
    tags = [('ENCUT',), ('ISPIN',), ('MAGMOM',), ('LDAUU',), ('ISMEAR', 'SIGMA'),
            ('EDIFF',), ('IBRION', 'NSW'), ('EDIFFG',), ('k-mesh',)]
    rows = []
    for group in tags:
        row = ['U (LDAUU)' if group == ('LDAUU',) else ' / '.join(group)]
        for phase in phases:
            values = []
            for label, values_in, mesh in data.get(phase, []):
                value = mesh if group == ('k-mesh',) else ' / '.join(values_in.get(k, 'Not set') for k in group)
                values.append((label + ': ' if label else '') + value)
            row.append('\n'.join(values) or 'Not supplied')
        rows.append(row)
    return table_slide(prs, 'INCAR: key parameters', ['Tag'] + phases, rows, energy_used,
                       notes=notes, widths=[2.6, 3.6, 3.6, 2.4], row_h=0.48)


def lit_slide(prs, heading, entry, base, conclusion, *, notes):
    """entry is a sources.json object with file and reference keys."""
    if not Path(base, entry['file']).is_file() or not entry['reference']:
        raise ValueError('Literature entry requires a screenshot and reference')
    s = _start(prs, heading, notes)
    with Image.open(Path(base, entry['file'])) as image:
        ratio = image.width / image.height
    h = min(4.65, 12.27 / ratio)
    c.lit(s, entry, base, Inches((13.333 - h * ratio) / 2), Inches(0.95), h=Inches(h))
    _conclude(s, conclusion, 22, top=5.75)
    c.source(s, entry['reference'], top=Inches(6.55))
    return s


def compare_slide(prs, heading, header, rows, conclusion, *, notes, **kwargs):
    if len(header) != 3 or any(re.search(r'match\s*/\s*differs', str(v), re.I) for v in header):
        raise ValueError('Comparisons require three columns, without Match / Differs')
    return table_slide(prs, heading, header, rows, conclusion, notes=notes, **kwargs)


def energy_diagram_slide(prs, heading, conclusion, *, notes, data=None, draw=None,
                         xlabel='Reaction coordinate', ylabel='Energy (eV)'):
    """Exactly one of data=[{label,x,y,color?,ls?}] or draw(ax) matplotlib callable."""
    if (data is None) == (draw is None):
        raise ValueError('Supply exactly one of data or draw(ax)')
    if data is not None and (not data or any(len(v['x']) != len(v['y']) for v in data)):
        raise ValueError('Every energy series needs equally sized x and y')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with plt.rc_context({'font.family': 'Arial', 'font.size': 20, 'axes.linewidth': 1.3,
                         'xtick.direction': 'in', 'ytick.direction': 'in'}):
        fig, ax = plt.subplots(figsize=(9, 4.5))
        if draw is not None:
            draw(ax)
        else:
            for v in data:
                ax.plot(v['x'], v['y'], label=v['label'], color=v.get('color'), ls=v.get('ls', '-'), lw=3)
            ax.legend(frameon=False, fontsize=16)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        fig.tight_layout()
        image = io.BytesIO()
        fig.savefig(image, format='png', dpi=220, bbox_inches='tight')
        plt.close(fig)
    image.seek(0)
    s = _start(prs, heading, notes)
    c.pic(s, image, Inches(1.6), Inches(0.95), h=Inches(4.95))
    _conclude(s, conclusion, 22)
    return s


placeholder = c.placeholder
