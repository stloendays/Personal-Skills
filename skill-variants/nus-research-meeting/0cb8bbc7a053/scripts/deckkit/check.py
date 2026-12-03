"""Audit group-meeting PPTX layout; optionally export WPS PNGs and a contact sheet."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from deckkit.core import shape_box
from lxml import etree
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

CJK = re.compile(r'[\u3400-\u9fff\uf900-\ufaff\U00020000-\U0003134f]')
EXPORTER = Path(r'C:\Users\ASUS\.claude\skills\windows-office-toolchain\scripts\Export-Slides.ps1')


def walk(container, group=None):
    for shape in container.shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk(shape, shape.shape_id)
        else:
            yield shape, group


def inherited(run, paragraph, frame, slide):
    """Resolve run -> paragraph -> list -> matching layout -> master text style."""
    candidates = list(run._r.xpath('./a:rPr'))
    candidates += list(paragraph._p.xpath('./a:pPr/a:defRPr'))
    level = paragraph.level + 1
    candidates += list(frame._txBody.xpath(f'./a:lstStyle/a:lvl{level}pPr/a:defRPr'))
    shape_element = frame._txBody.getparent()
    ph = shape_element.find('.//' + qn('p:ph'))
    kind = 'bodyStyle'
    if ph is not None:
        idx = int(ph.get('idx', '0'))
        for placeholder in slide.slide_layout.placeholders:
            if placeholder.placeholder_format.idx == idx:
                candidates += list(placeholder._element.xpath(f'.//a:lvl{level}pPr/a:defRPr'))
        if ph.get('type') in ('title', 'ctrTitle'):
            kind = 'titleStyle'
    candidates += list(slide.slide_layout.slide_master._element.xpath(f'.//p:{kind}/a:lvl{level}pPr/a:defRPr'))
    size = next((float(n.get('sz')) / 100 for n in candidates if n.get('sz')), 18.0)
    fill = next((n.find(qn('a:solidFill')) for n in candidates if n.find(qn('a:solidFill')) is not None), None)
    return size, fill


def rgb(fill, palette, color_map):
    if fill is None:
        return None
    node = next(iter(fill), None)
    if node is None:
        return None
    kind = etree.QName(node).localname
    value = node.get('val')
    if kind == 'srgbClr':
        raw = value
    elif kind == 'sysClr':
        raw = node.get('lastClr')
    elif kind == 'schemeClr':
        raw = palette.get(color_map.get(value, value))
    else:
        return None
    if raw is None:
        return None
    channels = [int(raw[i:i+2], 16) for i in (0, 2, 4)]
    for transform in node:
        v = int(transform.get('val', '100000')) / 100000
        name = etree.QName(transform).localname
        if name == 'lumMod':
            channels = [round(x * v) for x in channels]
        elif name == 'lumOff':
            channels = [min(255, round(x + 255 * v)) for x in channels]
        elif name == 'tint':
            channels = [round(x + (255 - x) * v) for x in channels]
        elif name == 'shade':
            channels = [round(x * v) for x in channels]
    return tuple(channels)


def audit(path):
    prs = Presentation(str(path))
    findings = []
    # The palette is resolved per master, since a deck can contain several themes.
    palettes = {}
    for master in prs.slide_masters:
        theme = etree.fromstring(master.part.part_related_by(RT.THEME).blob)
        palette = {}
        for node in theme.xpath('//*[local-name()="clrScheme"]/*'):
            value = node[0]
            palette[etree.QName(node).localname] = value.get('lastClr', value.get('val'))
        cmap = master._element.find(qn('p:clrMap'))
        palettes[master.part.partname] = (palette, dict(cmap.attrib) if cmap is not None else {})
    fonts = {}
    parameter_slides = []
    literature_seen = False
    for number, slide in enumerate(prs.slides, 1):
        palette, cmap = palettes[slide.slide_layout.slide_master.part.partname]
        slide_text = []
        table_count, red_cells = 0, 0
        flat = list(walk(slide))
        ink = {}  # shape_id -> estimated box of the rendered text, used for overlap and off-slide checks
        font_cells = {}
        def finding(code, message, shape=None, severity='warning', **details):
            item = {'slide': number, 'code': code, 'severity': severity, 'message': message}
            if shape is not None:
                item.update(shape_id=shape.shape_id, shape_name=shape.name)
            item.update(details)
            findings.append(item)
        fields = slide._element.xpath('.//a:fld[@type="slidenum"]/a:t')
        if not fields or any(f.text != str(number) for f in fields):
            finding('page_number', 'Missing or incorrect cached real slide number')
        if not slide.has_notes_slide or not slide.notes_slide.notes_text_frame.text.strip():
            finding('missing_notes', 'Slide has no speaker notes', severity='error')
        else:
            note = slide.notes_slide.notes_text_frame.text.strip()
            match = CJK.search(note)
            english = note[:match.start()] if match else note
            count = len(re.findall(r"\b[\w]+(?:['’-][\w]+)*\b", english))
            if not match or not re.search('[A-Za-z]', english):
                finding('notes_bilingual', 'Notes need English first, followed by Chinese')
            if not 70 <= count <= 150:
                finding('notes_length', f'English notes have {count} words; expected about 70–150')
            sentences = len(re.findall(r'[.!?](?:\s|$)', english))
            if not 4 <= sentences <= 7:
                finding('notes_sentences', f'English notes have approximately {sentences} sentences; expected 4–7')
        background = slide.background.fill
        if background.type is not None and str(background.type).startswith('SOLID'):
            if background.fore_color.type is not None and str(background.fore_color.type).startswith('RGB'):
                if str(background.fore_color.rgb) != 'FFFFFF':
                    finding('background', 'Slide background is not white')
        for shape, group in flat:
            x, y, w, h = shape_box(shape)
            text_shape = shape.has_text_frame and bool(shape.text.strip())
            if not text_shape and (x < 0 or y < 0 or x + w > prs.slide_width + 9144 or y + h > prs.slide_height + 9144):
                finding('outside_slide', 'Shape extends outside the slide', shape, box_inches=[round(x / 914400, 3) for x in shape_box(shape)])
            for field in shape._element.xpath('.//a:fld'):
                prop = field.find(qn('a:rPr'))
                if prop is not None and prop.get('sz') and int(prop.get('sz')) < 1200:
                    finding('small_text', 'Field text below 12 pt', shape)
            frames = []
            if shape.has_text_frame:
                frames.append((shape.text_frame, shape.width, shape.height, None, (255, 255, 255)))
            if shape.has_table:
                table_count += 1
                table = shape.table
                for ri, row in enumerate(table.rows):
                    for ci, cell in enumerate(row.cells):
                        fill = cell._tc.get_or_add_tcPr().find(qn('a:solidFill'))
                        color = rgb(fill, palette, cmap)
                        if fill is None and not cell._tc.xpath('./a:tcPr/a:noFill'):
                            finding('table_shading_unknown', f'Cell ({ri},{ci}) inherits table-style fill; explicit white required for reliable checking', shape)
                        # header row may carry the deck's dark header fill; body cells stay white
                        if color is not None and color != (255, 255, 255) and ri > 0:
                            finding('table_shading', f'Cell ({ri},{ci}) has nonwhite shading', shape)
                        if cell._tc.xpath('./a:tcPr/a:gradFill | ./a:tcPr/a:pattFill | ./a:tcPr/a:blipFill'):
                            finding('table_shading', f'Cell ({ri},{ci}) has a patterned/image/gradient fill', shape)
                        if len(cell._tc.xpath('./a:tcPr/a:lnL | ./a:tcPr/a:lnR | ./a:tcPr/a:lnT | ./a:tcPr/a:lnB')) < 4:
                            finding('table_grid', f'Cell ({ri},{ci}) lacks explicit borders on all sides', shape)
                        if str(cell.vertical_anchor) != 'MIDDLE (3)' or any(str(p.alignment) != 'CENTER (2)' for p in cell.text_frame.paragraphs):
                            finding('table_alignment', f'Cell ({ri},{ci}) is not centered horizontally and vertically', shape)
                        frames.append((cell.text_frame, table.columns[ci].width, row.height, (ri, ci), color or (255, 255, 255)))
                if table._tbl.tblPr.get('bandRow') not in ('0', 'false'):
                    finding('table_banding', 'Table enables banded rows', shape)
                headers = [cell.text for cell in table.rows[0].cells]
                if re.search(r'compar|literature', ' '.join(slide_text), re.I) and len(headers) != 3:
                    finding('comparison_columns', 'A comparison table should have three columns', shape)
                if any(re.search(r'match\s*/\s*differs', h, re.I) for h in headers):
                    finding('comparison_columns', 'Remove the Match / Differs column', shape)
            for frame, width, height, cell_pos, bg in frames:
                text = frame.text
                if not text.strip():
                    continue
                slide_text.append(text)
                if CJK.search(text):
                    finding('chinese_on_slide', 'Chinese character in visible slide text', shape, text=text)
                if ';' in text or ('—' in text and text.strip() != '—'):  # a lone dash is an empty-value placeholder
                    finding('written_register', 'Avoid em dashes and semicolons', shape, text=text)
                if re.search(r'\b(Headline\.|Worth pointing out)', text, re.I):
                    finding('written_register', 'Remove conversational opener', shape)
                max_size, lines, paragraph_space, total_lines, widest = 0, 0, 0, 0, 0
                min_size = 1000
                cell_red = False
                usable_w = max(1, width - frame.margin_left - frame.margin_right) / 914400 * 72
                for p in frame.paragraphs:
                    paragraph_width, largest = 0, 0
                    sizes = []
                    for run in p.runs:
                        if not run.text:
                            continue
                        size, fill = inherited(run, p, frame, slide)
                        sizes.append(size)
                        max_size, min_size = max(max_size, size), min(min_size, size)
                        largest = max(largest, size)
                        threshold = 10 if shape.name == 'deckkit:bond-label' else 12
                        if size < threshold:
                            finding('small_text', f'{size:g} pt text below {threshold} pt', shape, text=run.text)
                        color = rgb(fill, palette, cmap)
                        if color is not None:
                            r, g, b = color
                            lum = lambda c: 0.2126*c[0] + 0.7152*c[1] + 0.0722*c[2]
                            grey = max(color) - min(color) <= 15 and min(color) >= 65
                            # judged against the cell or shape background: white text on a dark header is fine
                            if abs(lum(color) - lum(bg)) < 90 or (grey and lum(bg) > 170):
                                finding('grey_or_light_text', f'Text colour #{r:02X}{g:02X}{b:02X}', shape, text=run.text)
                            cell_red |= r > 150 and g < 70 and b < 70
                        pixel_size = max(1, round(size * 4 / 3))
                        if pixel_size not in fonts:
                            fonts[pixel_size] = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', pixel_size)
                        # Arial metrics; linebreaks use their own rows. Office substitution can differ.
                        paragraph_width += max((fonts[pixel_size].getlength(part) * 0.75 for part in run.text.split('\v')), default=0)
                    if sizes:
                        line_count = max(1, math.ceil(paragraph_width / usable_w)) if frame.word_wrap is not False else 1
                        line_count = max(line_count, p.text.count('\v') + 1)
                        lines += line_count * largest * 1.12
                        total_lines += line_count
                        widest = max(widest, paragraph_width if frame.word_wrap is False else min(paragraph_width, usable_w))
                        paragraph_space += (p.space_after.pt if p.space_after else 0) + (p.space_before.pt if p.space_before else 0)
                        if frame.word_wrap is False and paragraph_width > usable_w * 1.08:
                            finding('likely_overflow', 'Unwrapped text likely exceeds width', shape, text=p.text, estimated_width_pt=round(paragraph_width, 1))
                if cell_pos is not None:
                    lo, hi = (14, 18) if cell_pos[0] == 0 else (12, 14)
                    if min_size < lo or max_size > hi:
                        font_cells.setdefault((shape.shape_id, cell_pos[0] == 0), [shape, lo, hi, set()])[3].update((min_size, max_size))
                    red_cells += cell_red
                if cell_pos is None:
                    sx, sy, sw, _ = shape_box(shape)
                    w_emu = widest / 72 * 914400
                    aligns = {str(p.alignment) for p in frame.paragraphs if p.text.strip()}
                    inner = sw - frame.margin_left - frame.margin_right
                    off = (inner - w_emu) / 2 if aligns == {'CENTER (2)'} else (inner - w_emu if aligns == {'RIGHT (3)'} else 0)
                    ink[shape.shape_id] = (sx + frame.margin_left + max(0, off), sy + frame.margin_top, w_emu, (lines + paragraph_space) / 72 * 914400)
                    ix, iy, iw, ih = ink[shape.shape_id]
                    if ix < 0 or iy < 0 or ix + iw > prs.slide_width + 9144 or iy + ih > prs.slide_height + 9144:
                        finding('outside_slide', 'Text (estimated extent) runs off the slide', shape, text=text[:60])
                if re.search(r'Source:', text) and not any(s.shape_type == MSO_SHAPE_TYPE.PICTURE for s, _ in flat):
                    finding('source_screenshot', 'Source-backed slide has no screenshot/picture', shape)
                role = shape.name.removeprefix('deckkit:')
                expected = {'table-conclusion': (16, 16), 'figure-conclusion': (20, 24), 'view-label': (20, 20), 'section': (20, 20)}
                if role in expected:
                    lo, hi = expected[role]
                    if min_size < lo or max_size > hi:
                        finding('role_font_range', f'{role} should use {lo}–{hi} pt', shape)
                if re.fullmatch(r'(front|top|side) view', text, re.I):
                    if min_size != 20 or max_size != 20 or any(not r.font.bold for p in frame.paragraphs for r in p.runs):
                        finding('view_label', 'View labels must be 20 pt bold', shape)
        for (_, header), (shape, lo, hi, sizes) in font_cells.items():
            finding('table_font_range', f"{'Header' if header else 'Body'} cells at {min(sizes):g}–{max(sizes):g} pt; expected {lo}–{hi}", shape)
        if table_count > 1:
            finding('multiple_tables', f'{table_count} tables on one slide', severity='error')
        if red_cells > 1:
            finding('red_cells', f'{red_cells} red table cells; highlight one value')
        for i, (a, ga) in enumerate(flat):
            for b, gb in flat[i+1:]:
                if ga is not None and ga == gb:
                    continue
                atext = a.has_table or (a.has_text_frame and bool(a.text.strip()))
                btext = b.has_table or (b.has_text_frame and bool(b.text.strip()))
                if not (atext and btext):
                    continue
                ax, ay, aw, ah = ink.get(a.shape_id, shape_box(a))
                bx, by, bw, bh = ink.get(b.shape_id, shape_box(b))
                dx = min(ax+aw, bx+bw) - max(ax, bx)
                dy = min(ay+ah, by+bh) - max(ay, by)
                if dx > 0.03 * 914400 and dy > 0.03 * 914400:
                    finding('overlap', 'Text overlaps another text-bearing shape (estimated text extent)', a,
                            other_shape_id=b.shape_id, other_shape_name=b.name)
        all_text = '\n'.join(slide_text)
        if 'INCAR: key parameters' in all_text:
            parameter_slides.append(number)
            required = ['ENCUT', 'ISPIN', 'MAGMOM', 'LDAUU', 'ISMEAR', 'SIGMA', 'EDIFF', 'IBRION', 'NSW', 'EDIFFG', 'k-mesh']
            missing = [tag for tag in required if tag not in all_text]
            if missing:
                finding('parameter_rows', 'Missing parameter rows: ' + ', '.join(missing))
            if not all(v in all_text for v in ('Tag', 'Relaxation', 'Final single point')) or not re.search(r'gas.phase|CH₄\(g\)', all_text, re.I):
                finding('parameter_columns', 'Expected Tag | Relaxation | Final single point | gas-phase reference')
            if not re.search(r'energ(?:y|ies).*E[₀0]|E[₀0].*energ', all_text, re.I):
                finding('energy_used', 'Parameter slide needs an energy-used line')
            for shape, _ in flat:
                if shape.has_table:
                    for row in list(shape.table.rows)[1:]:
                        label = row.cells[0].text
                        values = [cell.text for cell in list(row.cells)[1:]]
                        if label in ('ENCUT', 'ISPIN'):
                            expected_value = 450 if label == 'ENCUT' else 2
                            if any(any(float(v) != expected_value for v in re.findall(r'(?<![A-Za-z])\d+(?:\.\d+)?', text)) for text in values):
                                finding('parameter_settings', f'{label} must be {expected_value} in comparable new calculations', shape)
            if re.search(r'\b(PREC|LASPH|LREAL|NCORE|KPAR|AMIX|BMIX|POTCAR)\b|VASP version', all_text):
                finding('parameter_technical_tags', 'Remove technical tags/version/POTCAR dates')
        if re.search(r'job script and acceptance|issues found|stage[ -]A|first attempt gave', all_text, re.I):
            finding('forbidden_content', 'Forbidden slide/process narrative/stage-A content')
        if any(t.startswith('Source:') for t in slide_text):
            literature_seen = True
        if number == 1 and 'Group meeting' in all_text:
            for shape, _ in flat:
                if shape.has_text_frame and shape.text.strip() and not shape._element.xpath('.//a:fld'):
                    if any(str(p.alignment) != 'CENTER (2)' for p in shape.text_frame.paragraphs):
                        finding('title_centering', 'Title-slide text must be centered', shape)
                    if shape.width < prs.slide_width * 0.95:
                        finding('title_width', 'Title-slide text box should span the slide width', shape)
    if len(parameter_slides) != 1:
        findings.append({'slide': 0, 'code': 'parameter_slide_count', 'severity': 'warning',
                         'message': f'Expected one INCAR: key parameters slide; found {len(parameter_slides)}'})
    if literature_seen and not any(s.has_text_frame and s.text.strip() == 'References' for s, _ in walk(prs.slides[-1])):
        findings.append({'slide': len(prs.slides), 'code': 'references', 'severity': 'warning', 'message': 'Literature screenshots need a final References slide'})
    counts = dict(sorted(Counter(f['code'] for f in findings).items()))
    return {'deck': str(path.resolve()), 'slide_count': len(prs.slides), 'finding_count': len(findings),
            'flagged_slides': sorted({f['slide'] for f in findings if f['slide']}), 'counts': counts,
            'findings': findings, 'limitations': [
                'Overflow and overlap are estimates from font metrics and shape boxes; confirm flagged slides in rendered PNGs.',
                'On-slide CJK check covers editable text, not pixels inside screenshots.',
                'Scientific correctness, source support, note translation equivalence, core-data-only plots, real-cell vacuum and structure framing require human review.',
                'Theme-dependent text uses run/paragraph/layout/master inheritance; unresolvable automatic colours are not classified.',
                'Some historical slides omit semantic roles. Their concluding sentence, section-label style and subtitle intent need visual review.']}


def export_contact_sheet(deck, directory):
    directory.mkdir(parents=True, exist_ok=True)
    command = ['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(EXPORTER),
               '-Path', str(deck.resolve()), '-OutDir', str(directory.resolve()), '-Width', '1500']
    result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
    if result.returncode:
        return {'status': 'failed', 'returncode': result.returncode, 'output': (result.stdout + result.stderr).strip()}
    paths = sorted(directory.glob('slide-*.png'), key=lambda p: int(p.stem.split('-')[-1]))
    expected = len(Presentation(str(deck)).slides)
    if len(paths) != expected:
        return {'status': 'failed', 'output': f'WPS returned {len(paths)} PNGs for {expected} slides'}
    cols = min(4, len(paths))
    thumb_w, label_h = 384, 28
    with Image.open(paths[0]) as first:
        thumb_h = round(thumb_w * first.height / first.width)
    sheet = Image.new('RGB', (cols * 400, math.ceil(len(paths)/cols) * (thumb_h + label_h + 16)), 'white')
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(paths):
        x, y = (i % cols)*400 + 8, (i // cols)*(thumb_h + label_h + 16) + 8
        with Image.open(path) as image:
            image.thumbnail((thumb_w, thumb_h))
            sheet.paste(image.convert('RGB'), (x, y + label_h))
        draw.text((x, y), f'Slide {i+1}', fill='black', font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 20))
    output = directory / 'contact_sheet.jpg'
    sheet.save(output, quality=90)
    return {'status': 'ok', 'slides': len(paths), 'contact_sheet': str(output.resolve()), 'width': sheet.width}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('deck', type=Path)
    parser.add_argument('--png-dir', type=Path)
    parser.add_argument('--report', type=Path, help='Default: current directory/<deck stem>.check.json')
    args = parser.parse_args()
    if not args.deck.is_file():
        parser.error(f'No such deck: {args.deck}')
    report = audit(args.deck)
    if args.png_dir:
        try:
            report['render'] = export_contact_sheet(args.deck, args.png_dir)
        except subprocess.TimeoutExpired:
            report['render'] = {'status': 'failed', 'output': 'WPS COM export exceeded 60 seconds; inspect session before retrying'}
    output = args.report or Path.cwd() / (args.deck.stem + '.check.json')
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"{args.deck.name}: {report['slide_count']} slides; {report['finding_count']} findings; {len(report['flagged_slides'])} flagged slides")
    for code, count in report['counts'].items():
        print(f'  {code}: {count}')
    print('Flagged slides: ' + ', '.join(map(str, report['flagged_slides'])))
    print('JSON: ' + str(output.resolve()))
    if args.png_dir:
        render = report['render']
        print('Render: ' + render['status'] + '; ' + render.get('contact_sheet', render.get('output', '')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
