"""Compare slide content and embedded source images, with 0.05 inch position tolerance."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from deckkit.core import shape_box
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


def shapes(container):
    for shape in container.shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from shapes(shape)
        else:
            yield shape


def snapshot(slide):
    text, tables, pictures = [], [], []
    norm = lambda value: re.sub(r'\s+', ' ', value).strip()
    for shape in shapes(slide):
        if shape.has_text_frame:
            text.append(norm(shape.text))
        if shape.has_table:
            cells = [[norm(cell.text) for cell in row.cells] for row in shape.table.rows]
            tables.append(cells)
            text.extend(value for row in cells for value in row)
        if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
            pictures.append({'sha256': hashlib.sha256(shape.image.blob).hexdigest(),
                             'box': [v / 914400 for v in shape_box(shape)]})
    notes = norm(slide.notes_slide.notes_text_frame.text) if slide.has_notes_slide else ''
    return {'text': text, 'tables': tables, 'pictures': pictures, 'notes': notes}


def compare(a, b, tolerance=0.05):
    left, right = Presentation(str(a)), Presentation(str(b))
    differences = []
    if len(left.slides) != len(right.slides):
        differences.append(f'Slide count: {len(left.slides)} != {len(right.slides)}')
    for i, (sa, sb) in enumerate(zip(left.slides, right.slides), 1):
        x, y = snapshot(sa), snapshot(sb)
        for key in ('text', 'tables', 'notes'):
            if x[key] != y[key]:
                differences.append(f'Slide {i}: {key} differ: ' + json.dumps({'a': x[key], 'b': y[key]}, ensure_ascii=False))
        if len(x['pictures']) != len(y['pictures']):
            differences.append(f"Slide {i}: picture count {len(x['pictures'])} != {len(y['pictures'])}")
        for j, (pa, pb) in enumerate(zip(x['pictures'], y['pictures']), 1):
            if pa['sha256'] != pb['sha256']:
                differences.append(f'Slide {i}, picture {j}: source image SHA-256 differs')
            if any(abs(v - w) > tolerance for v, w in zip(pa['box'], pb['box'])):
                differences.append(f"Slide {i}, picture {j}: box differs (inches) {pa['box']} != {pb['box']}")
    return {'a_slides': len(left.slides), 'b_slides': len(right.slides),
            'position_tolerance_inches': tolerance, 'differences': differences}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('a', type=Path)
    parser.add_argument('b', type=Path)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    for path in (args.a, args.b):
        if not path.is_file():
            parser.error(f'No such deck: {path}')
    result = compare(args.a, args.b)
    print(f"Slides: {result['a_slides']} vs {result['b_slides']}; picture box tolerance: 0.05 in")
    print('\n'.join(result['differences']) or 'No differences (slide text, tables, notes, picture counts, source hashes and boxes).')
    if args.json:
        args.json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    return bool(result['differences'])


if __name__ == '__main__':
    raise SystemExit(main())
