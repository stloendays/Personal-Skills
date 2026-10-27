#!/usr/bin/env python3
"""Local, CPU-only visual triage; unchanged paths exit before imaging imports."""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import time
from datetime import datetime, timezone

DIFF_THRESHOLD = 20
DIFF_DILATE = 5
DIFF_MERGE_GAP = 12
SMALL_CHANGE = .005
OVERLAP_SHARE = .15
LOW_CONFIDENCE = .60
MARK_RESIDUAL_SHARE = .20
MARK_COLOR_DISTANCE = 70
CONTRAST_MIN = 1.6
# OCR boxes hug the glyphs: their height is about the cap height, ~0.75 of the font size.
OCR_GLYPH_TO_FONT = .75
OCR_XHEIGHT_TO_FONT = .52
SMALL_TEXT_MARGIN = .3
PHOTO_BLOCK = 32
PHOTO_COLORS = 48
PHOTO_SHARE = .5
LOW_CONF_MIN_CHARS = 3
LOW_CONFIDENCE_REPORT = .50
OCR_BOX_INSET = .12
EDGE_BAND = 2
EDGE_CONTENT_SHARE = .08
BLANK_SHARE = .0001
THUMB_SIDE = 900
CROP_SIDE = 500
DIFF_SIDE = 600
BORDER_MIN_SHARE = .25
DECORATION_SPAN = .5
DECORATION_COLOR_STD = 12
DECORATION_CHROMA = 20
DIFF_MIN_COMPONENT_AREA = 4
OCR_LINE_CENTER_SHARE = .45
OCR_LINE_GAP_HEIGHTS = 3
# A panel line must pass through the middle of the text, not graze the padded OCR box edge.
PANEL_INTERIOR_SHARE = .3
# The same finding at the same place on this many pages of one batch is a template element (logo, footer).
TEMPLATE_REPEATS = 3
TEMPLATE_GRID = 8
PANEL_CROSS_SHARE = .7
KMEANS_SAMPLE_PIXELS = 4000
MIN_TEXT_CLUSTER_SHARE = .05
BACKGROUND_COLOR_DISTANCE = 35
EDGE_INNER_BAND = 8
EDGE_INNER_SHARE = .01
GREEK = r'\b(?:Phi|sigma|tau|alpha|beta|Delta|mu|theta|gamma|epsilon|lambda|omega|rho|psi|eta|zeta|kappa|pi)\b'
EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tif', '.tiff', '.pdf'}
CACHE = Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'vcheck'
PDF_PY = r'D:\Research\CatalystForge\.venv\Scripts\python.exe'
PDF_RENDER = r'C:\Users\ASUS\.claude\skills\windows-office-toolchain\scripts\pdf2png.py'


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def fit(im, side):
    result = im.copy()
    result.thumbnail((side, side))
    return result


def union(a, b):
    x, y = min(a[0], b[0]), min(a[1], b[1])
    return [x, y, max(a[0]+a[2], b[0]+b[2])-x, max(a[1]+a[3], b[1]+b[3])-y]


def intersection(a, b):
    return max(0, min(a[0]+a[2], b[0]+b[2])-max(a[0], b[0])) * max(0, min(a[1]+a[3], b[1]+b[3])-max(a[1], b[1]))


def normalize(s):
    return re.sub(r'\s+', '', s).casefold()


def fuzzy_contains(needle, haystack):
    if needle in haystack:
        return True
    # Semi-global edit distance: free haystack prefix/suffix, bounded errors.
    errors = min(2, len(needle)//5)
    prev = [0] * (len(haystack)+1)
    for i, c in enumerate(needle, 1):
        cur = [i]
        for j, d in enumerate(haystack, 1):
            cur.append(min(cur[-1]+1, prev[j]+1, prev[j-1]+(c != d)))
        prev = cur
    return min(prev) <= errors


def changed_regions(old, new, native_size, out):
    before = old.resize(new.size)
    delta = cv2.absdiff(np.asarray(before), np.asarray(new))
    mask = (delta > DIFF_THRESHOLD).astype('uint8')
    share = float(mask.mean())
    count, labels, stats, _ = cv2.connectedComponentsWithStats(cv2.dilate(mask, np.ones((DIFF_DILATE, DIFF_DILATE), np.uint8)))
    boxes = [list(map(int, s[:4])) for s in stats[1:] if s[4] >= DIFF_MIN_COMPONENT_AREA]
    merged = []
    while boxes:
        box = boxes.pop()
        again = True
        while again:
            again = False
            for other in boxes[:]:
                padded = [box[0]-DIFF_MERGE_GAP, box[1]-DIFF_MERGE_GAP, box[2]+2*DIFF_MERGE_GAP, box[3]+2*DIFF_MERGE_GAP]
                if intersection(padded, other):
                    box = union(box, other)
                    boxes.remove(other)
                    again = True
        merged.append(box)
    rows = []
    for x,y,w,h in merged:
        box = (max(0,x-5), max(0,y-5), min(new.width,x+w+5), min(new.height,y+h+5))
        left, right = fit(before.crop(box).convert('RGB'), DIFF_SIDE), fit(new.crop(box).convert('RGB'), DIFF_SIDE)
        row = Image.new('RGB', (left.width+right.width+12, max(left.height,right.height)+24), 'white')
        row.paste(left,(0,24)); row.paste(right,(left.width+12,24))
        ImageDraw.Draw(row).text((2,4), 'before | after', fill='black')
        rows.append(row)
    if rows:
        sheet = Image.new('RGB',(max(r.width for r in rows),sum(r.height for r in rows)), 'white')
        y = 0
        for row in rows:
            sheet.paste(row,(0,y)); y += row.height
        sheet.save(out / 'diff.jpg')
    sx, sy = native_size[0]/new.width, native_size[1]/new.height
    return {'area_fraction': share, 'size_changed': old.size != new.size,
            'regions': [[round(x*sx),round(y*sy),round(w*sx),round(h*sy)] for x,y,w,h in merged],
            'path': str(out/'diff.jpg') if rows else None}


def inspect_image(path, sha, previous, args, engine, identity=None, source_dpi=None):
    start = time.perf_counter()
    out = (Path(args.out)/f'{path.stem}-{sha[:8]}' if args.out else CACHE/'out'/f'{path.stem}-{sha[:8]}')
    out.mkdir(parents=True, exist_ok=True)
    im_source = Image.open(path)
    im = im_source.convert('RGB')
    arr = np.asarray(im)
    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    h,w = gray.shape
    # Embedded photographs and screenshots: many distinct colours per block. Text inside them is source content,
    # so contrast, marks, low-confidence and language checks skip it (layout checks still run).
    q = (arr >> 3).astype(np.int32)
    codes = (q[..., 0] << 10) | (q[..., 1] << 5) | q[..., 2]
    photo = np.zeros(((h + PHOTO_BLOCK - 1) // PHOTO_BLOCK, (w + PHOTO_BLOCK - 1) // PHOTO_BLOCK), bool)
    for by in range(photo.shape[0]):
        for bx in range(photo.shape[1]):
            photo[by, bx] = len(np.unique(codes[by*PHOTO_BLOCK:(by+1)*PHOTO_BLOCK, bx*PHOTO_BLOCK:(bx+1)*PHOTO_BLOCK])) > PHOTO_COLORS
    thumb = fit(im.convert('L'), THUMB_SIDE)
    key = hashlib.sha1(str(identity or path).encode()).hexdigest()
    thumb_path = CACHE/'thumbs'/f'{key}.png'
    diff = changed_regions(Image.open(thumb_path), thumb, im.size, out) if previous and previous['sha1'] != sha and thumb_path.exists() else None
    ocr_path = CACHE/'ocr'/f'{sha}.json'
    ocr_seconds = 0.0
    if ocr_path.exists():
        text = json.loads(ocr_path.read_text(encoding='utf-8'))
    else:
        ts = time.perf_counter()
        result, _ = engine(cv2.cvtColor(arr, cv2.COLOR_RGB2BGR))
        text = []
        for quad, string, confidence in result or []:
            q = np.asarray(quad)
            x,y = q.min(axis=0); x2,y2 = q.max(axis=0)
            text.append({'text': string, 'box': [int(x),int(y),int(x2-x),int(y2-y)], 'quad': q.tolist(), 'confidence': float(confidence)})
        save_json(ocr_path, text)
        ocr_seconds = time.perf_counter()-ts
    lines = []
    for item in sorted(text,key=lambda t:(t['box'][1],t['box'][0])):
        box = item['box']
        matches = [line for line in lines if abs((line['box'][1]+line['box'][3]/2)-(box[1]+box[3]/2)) < min(line['box'][3],box[3])*OCR_LINE_CENTER_SHARE and max(0,box[0]-line['box'][0]-line['box'][2],line['box'][0]-box[0]-box[2]) < max(box[3],line['box'][3])*OCR_LINE_GAP_HEIGHTS]
        if matches:
            line = min(matches,key=lambda l:abs(l['box'][0]-box[0]))
            line['items'].append(item); line['box'] = union(line['box'],box)
        else:
            lines.append({'box':box[:], 'items':[item]})
    for line in lines:
        line['text'] = ' '.join(t['text'] for t in sorted(line.pop('items'),key=lambda t:t['box'][0]))
    save_json(out/'text.json', {'items':text,'lines':lines})
    findings = []
    def flag(kind, box, detail):
        findings.append({'id':len(findings)+1,'kind':kind,'box':list(map(int,box)),'detail':detail})
    dpi = args.dpi or (im_source.info.get('dpi') or [0])[0] or source_dpi or (w/args.width_in if args.width_in else w/13.333 if args.rules == 'slide' else None)
    edges = cv2.Canny(gray, 80, 180)
    detected = cv2.HoughLinesP(edges,1,np.pi/180,threshold=100,minLineLength=int(min(w,h)*BORDER_MIN_SHARE),maxLineGap=8)
    borders = []
    for x1,y1,x2,y2 in ([] if detected is None else detected.reshape(-1,4)):
        if abs(x1-x2)<3 or abs(y1-y2)<3:
            borders.append((int(x1),int(y1),int(x2),int(y2)))
    for i,item in enumerate(text):
        box = item['box']; x,y,bw,bh = box
        for other in text[i+1:]:
            a, b = box, other['box']
            inner_a = [a[0]+a[2]*OCR_BOX_INSET,a[1]+a[3]*OCR_BOX_INSET,a[2]*(1-2*OCR_BOX_INSET),a[3]*(1-2*OCR_BOX_INSET)]
            inner_b = [b[0]+b[2]*OCR_BOX_INSET,b[1]+b[3]*OCR_BOX_INSET,b[2]*(1-2*OCR_BOX_INSET),b[3]*(1-2*OCR_BOX_INSET)]
            if intersection(inner_a,inner_b) > OVERLAP_SHARE * min(inner_a[2]*inner_a[3],inner_b[2]*inner_b[3]):
                flag('text_overlap',union(box,other['box']),'OCR boxes overlap >15% of smaller box')
        cells = photo[max(0,y)//PHOTO_BLOCK:(min(h,y+bh)-1)//PHOTO_BLOCK+1, max(0,x)//PHOTO_BLOCK:(min(w,x+bw)-1)//PHOTO_BLOCK+1]
        in_photo = args.rules != 'frame' and cells.size > 0 and cells.mean() > PHOTO_SHARE
        if not in_photo and item['confidence'] < LOW_CONFIDENCE_REPORT and len(re.findall(r'[A-Za-z0-9\u3400-\u9fff]', item['text'])) >= LOW_CONF_MIN_CHARS:
            flag('low_conf',box,f"OCR confidence {item['confidence']:.2f}")
        if x<=1 or y<=1 or x+bw>=w-1 or y+bh>=h-1:
            flag('clipped_text',box,'OCR box touches image edge')
        # Only a horizontal line through the middle of a label counts (a leader or dashed line striking it out);
        # vertical lines next to text are table grids, axes and screenshot borders that OCR boxes merge across.
        # A sentence's own strokes, or a tick and spine beside a label, stop at the label; a line through it runs past both ends.
        elif not in_photo and any(abs(y1-y2)<3 and y+bh*PANEL_INTERIOR_SHARE<y1<y+bh*(1-PANEL_INTERIOR_SHARE) and min(max(x1,x2),x+bw)-max(min(x1,x2),x)>bw*PANEL_CROSS_SHARE and min(x1,x2)<x-bh and max(x1,x2)>x+bw+bh for x1,y1,x2,y2 in borders):
            flag('struck_text',box,'Horizontal line runs through the middle of the text')
        # Robust two-colour fit. Ignore antialias pixels near the segment between centres.
        patch = arr[max(0,y):min(h,y+bh),max(0,x):min(w,x+bw)]
        pixels = patch.reshape(-1,3).astype(np.float32)
        if len(pixels)<2:
            continue
        samples = pixels[::max(1,len(pixels)//KMEANS_SAMPLE_PIXELS)]
        _, labels, centres = cv2.kmeans(samples,2,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,20,.5),1,cv2.KMEANS_PP_CENTERS)
        vector = centres[1]-centres[0]
        projection = np.clip(((samples-centres[0])@vector)/max(1,float(vector@vector)),0,1)
        residual = np.linalg.norm(samples-(centres[0]+projection[:,None]*vector),axis=1)
        if not in_photo and re.search(r'[A-Za-z0-9\u3400-\u9fff]',item['text']) and np.mean(residual>MARK_COLOR_DISTANCE)>MARK_RESIDUAL_SHARE:
            flag('text_on_marks',box,'Text region contains substantial third-colour structure')
        rgb = np.clip(centres/255,0,1)
        linear = np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
        lum = linear @ np.array([.2126,.7152,.0722])
        contrast = (max(lum)+.05)/(min(lum)+.05)
        if not in_photo and item['confidence'] >= .8 and contrast<CONTRAST_MIN and min(np.bincount(labels.ravel(),minlength=2))/len(samples)>MIN_TEXT_CLUSTER_SHARE:
            flag('low_contrast',box,f'Text/background contrast approximately {contrast:.2f}:1')
        if dpi:
            glyph_height = bh if bw>=bh or len(item['text'].strip())<=2 else bw
            # Lowercase-only words without ascenders span the x-height (~0.5 of the font size), not the cap height.
            ratio = OCR_GLYPH_TO_FONT if re.search(r'[A-Z0-9bdfhklt]', item['text']) else OCR_XHEIGHT_TO_FONT
            font_pt = glyph_height*72/dpi/ratio
            # Shapes misread as glyphs (legend markers, symbol rows) come back with low confidence or one character.
            if item['confidence'] >= .8 and len(re.findall(r'[A-Za-z0-9]', item['text'])) >= 2 and font_pt < args.min_pt - SMALL_TEXT_MARGIN:
                flag('small_text',box,f'Estimated font size {font_pt:.1f} pt at {dpi:.0f} DPI')
        if re.search(GREEK,item['text'],re.I) and re.search(r'[=+−*^_0-9<>]|\b(?:eV|log|sin|cos)\b',item['text']):
            flag('spelled_greek',box,'Spelled-out Greek name in math-like context')
        if args.rules == 'frame' and '。' in item['text']:
            flag('frame_punctuation',box,'Chinese full stop in on-screen text')
        if args.rules == 'frame' and re.search(r'(?:https?://|www\.)\S+',item['text'],re.I):
            flag('frame_url',box,'URL in on-screen text')
    if args.rules == 'frame':
        for line in lines:
            if re.search(r'[，、；：]\s*$',line['text']):
                flag('frame_punctuation',line['box'],'Line ends in Chinese punctuation')
        found, points = cv2.QRCodeDetector().detect(cv2.cvtColor(arr,cv2.COLOR_RGB2BGR))
        if found:
            q = points.reshape(-1,2); x,y = q.min(axis=0); x2,y2 = q.max(axis=0)
            flag('frame_qr',[x,y,x2-x,y2-y],'QR code detected')
    # Edge mode is meaningful for page/figure assets; photographs routinely fill the frame.
    bg = np.median(np.concatenate([arr[0],arr[-1],arr[:,0],arr[:,-1]]),axis=0)
    ink = np.max(abs(arr.astype(float)-bg),axis=2)>BACKGROUND_COLOR_DISTANCE
    if ink.mean()<BLANK_SHARE:
        flag('cut_content',[0,0,w,h],'Almost blank image')
    if args.rules in ('figure','slide'):
        for label,band,box in [('top',ink[:EDGE_BAND],[0,0,w,EDGE_BAND]),('bottom',ink[-EDGE_BAND:],[0,h-EDGE_BAND,w,EDGE_BAND]),('left',ink[:,:EDGE_BAND],[0,0,EDGE_BAND,h]),('right',ink[:,-EDGE_BAND:],[w-EDGE_BAND,0,EDGE_BAND,h])]:
            adjacent = {'top':ink[EDGE_BAND:EDGE_BAND+EDGE_INNER_BAND], 'bottom':ink[-EDGE_BAND-EDGE_INNER_BAND:-EDGE_BAND], 'left':ink[:,EDGE_BAND:EDGE_BAND+EDGE_INNER_BAND], 'right':ink[:,-EDGE_BAND-EDGE_INNER_BAND:-EDGE_BAND]}[label]
            strip = {'top':arr[:EDGE_BAND], 'bottom':arr[-EDGE_BAND:], 'left':arr[:,:EDGE_BAND], 'right':arr[:,-EDGE_BAND:]}[label]
            colours = strip[band]
            decoration = args.rules=='slide' and band.mean()>DECORATION_SPAN and len(colours)>0 and float(colours.std(axis=0).max())<DECORATION_COLOR_STD and float(np.ptp(colours.mean(axis=0)))>DECORATION_CHROMA
            if band.mean()>EDGE_CONTENT_SHARE and adjacent.mean()>EDGE_INNER_SHARE and not decoration:
                flag('cut_content',box,f'Non-background content reaches {label} edge ({band.mean():.0%})')
    haystack = normalize(' '.join(line['text'] for line in lines))
    for expected in args.expect:
        if not fuzzy_contains(normalize(expected),haystack):
            flag('expect_missing',[0,0,w,h],f'Expected text missing: {expected}')
    preview = fit(im,args.preview)
    draw = ImageDraw.Draw(preview)
    sx,sy = preview.width/w, preview.height/h
    for f in findings:
        x,y,bw,bh = f['box']
        draw.rectangle((x*sx,y*sy,(x+bw)*sx,(y+bh)*sy),outline='red',width=2)
        draw.text((x*sx,max(0,y*sy-11)),str(f['id']),fill='red',stroke_width=1,stroke_fill='white')
        crops = out/'crops'; crops.mkdir(exist_ok=True)
        crop = fit(im.crop((max(0,x-8),max(0,y-8),min(w,x+bw+8),min(h,y+bh+8))),CROP_SIDE)
        crop.save(crops/f"{f['id']}.png")
        f['crop'] = str(crops/f"{f['id']}.png")
    if not args.sheet:
        preview.save(out/'preview.jpg',quality=85)
    thumb.save(thumb_path)
    verdict = f'FLAGS {len(findings)}' if findings else 'OK'
    record = {'path':str(path),'sha1':sha,'checked_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),'verdict':verdict,'dimensions':[w,h],'dpi':dpi,'findings':findings,'diff':diff,'outputs':{'directory':str(out),'text':str(out/'text.json'),'preview':str(out/'preview.jpg') if not args.sheet else None},'timing':{'ocr':ocr_seconds,'rest':time.perf_counter()-start-ocr_seconds},'ocr_cached':ocr_seconds==0}
    return record, preview


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs',nargs='+')
    parser.add_argument('--out'); parser.add_argument('--preview',type=int,default=900)
    parser.add_argument('--force',action='store_true'); parser.add_argument('--expect',nargs='+',action='extend',default=[])
    parser.add_argument('--expect-file'); parser.add_argument('--dpi',type=float); parser.add_argument('--width-in',type=float)
    parser.add_argument('--min-pt',type=float,default=5)
    parser.add_argument('--rules',choices=['figure','slide','frame','screenshot'],default='figure')
    parser.add_argument('--sheet',action='store_true'); parser.add_argument('--json',action='store_true')
    args = parser.parse_args()
    paths = []
    for value in args.inputs:
        path = Path(value).resolve()
        if not path.exists(): parser.error(f'Input does not exist: {path}')
        paths.extend(sorted(p for p in path.rglob('*') if p.suffix.lower() in EXTENSIONS) if path.is_dir() else [path])
    paths = list(dict.fromkeys(paths))
    if not paths or any(p.suffix.lower() not in EXTENSIONS for p in paths): parser.error('No supported image/PDF inputs')
    if args.preview<=0 or args.min_pt<=0 or any(n is not None and n<=0 for n in (args.dpi,args.width_in)): parser.error('Sizes and DPI must be positive')
    if args.expect_file:
        expected = Path(args.expect_file)
        if not expected.is_file(): parser.error('expect-file does not exist')
        args.expect.extend(s.strip() for s in expected.read_text(encoding='utf-8').splitlines() if s.strip())
    for folder in ('out','ocr','thumbs','pdf'): (CACHE/folder).mkdir(parents=True,exist_ok=True)
    index_path = CACHE/'index.json'
    index = json.loads(index_path.read_text(encoding='utf-8')) if index_path.exists() else {}
    pending, records = [], []
    for path in paths:
        with path.open('rb') as stream:
            sha = hashlib.file_digest(stream,'sha1').hexdigest()
        prev = index.get(str(path))
        if prev and prev['sha1']==sha and not args.force:
            records.append(dict(prev,status='UNCHANGED'))
        else:
            pending.append((path,sha,prev))
    engine_seconds = 0
    if pending:
        global np, cv2, Image, ImageDraw
        import numpy as np
        import cv2
        from PIL import Image, ImageDraw
        from rapidocr_onnxruntime import RapidOCR
        cv2.setNumThreads(2)
        cv2.setRNGSeed(0)
        ts = time.perf_counter()
        engine = RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1, det_use_cuda=False, cls_use_cuda=False, rec_use_cuda=False, rec_text_score=0.0)
        engine_seconds = time.perf_counter()-ts
        tiles = []
        new_records = []
        for path,sha,prev in pending:
            if path.suffix.lower()=='.pdf':
                render_dir = CACHE/'pdf'/sha
                ts = time.perf_counter()
                if not render_dir.exists():
                    subprocess.run([PDF_PY,PDF_RENDER,str(path),str(render_dir),str((args.dpi or 144)/72)],check=True,stdout=subprocess.DEVNULL)
                pages = []
                for page_index,page in enumerate(sorted(render_dir.glob('*.png'))):
                    page_sha = hashlib.file_digest(page.open('rb'),'sha1').hexdigest()
                    old_pages = prev['pages'] if prev else []
                    prior = old_pages[page_index] if page_index<len(old_pages) else None
                    record,preview = inspect_image(page,page_sha,prior,args,engine,identity=f'{path}#page-{page_index+1}',source_dpi=args.dpi or 144)
                    pages.append(record); tiles.append((record,preview)); index[str(page)] = record
                record = {'path':str(path),'sha1':sha,'checked_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),'verdict':f"FLAGS {sum(len(p['findings']) for p in pages)}" if any(p['findings'] for p in pages) else 'OK','pages':pages,'timing':{'ocr':sum(p['timing']['ocr'] for p in pages),'rest':time.perf_counter()-ts-sum(p['timing']['ocr'] for p in pages)}}
            else:
                record,preview = inspect_image(path,sha,prev,args,engine)
                tiles.append((record,preview))
            index[str(path)] = record
            records.append(record); new_records.append(record)
        items = [page for r in new_records for page in r.get('pages',[r])]
        spot = lambda f: (f['kind'],)+tuple(round(v/TEMPLATE_GRID) for v in f['box'])
        counts = Counter(k for item in items for k in {spot(f) for f in item['findings']})
        for item in items:
            kept = [f for f in item['findings'] if counts[spot(f)] < TEMPLATE_REPEATS]
            item['template_findings'] = len(item['findings'])-len(kept)
            item['findings'] = kept
            item['verdict'] = f'FLAGS {len(kept)}' if kept else 'OK'
        for r in new_records:
            if 'pages' in r:
                n = sum(len(pg['findings']) for pg in r['pages'])
                r['verdict'] = f'FLAGS {n}' if n else 'OK'
        if args.sheet:
            cols = min(4,math.ceil(math.sqrt(len(tiles))))
            tile_w = min(400,1600//cols)
            tile_h = max(fit(p,tile_w-12).height for _,p in tiles)+30
            sheet = Image.new('RGB',(cols*tile_w,math.ceil(len(tiles)/cols)*tile_h),'white')
            draw = ImageDraw.Draw(sheet)
            for i,(r,p) in enumerate(tiles):
                p = fit(p,tile_w-12); x,y = (i%cols)*tile_w,(i//cols)*tile_h
                sheet.paste(p,(x+6,y+24)); draw.text((x+6,y+5),f'{i+1}: {Path(r["path"]).name}',fill='black')
                if r['findings']: draw.rectangle((x+1,y+1,x+tile_w-2,y+tile_h-2),outline='red',width=3)
            sheet_key = hashlib.sha1(''.join(r['sha1'] for r,_ in tiles).encode()).hexdigest()[:8]
            sheet_dir = Path(args.out) if args.out else CACHE/'out'/f'sheet-{sheet_key}'
            sheet_dir.mkdir(parents=True,exist_ok=True); sheet_path = sheet_dir/'sheet.jpg'
            sheet.save(sheet_path,quality=85)
            for r,_ in tiles: r['outputs']['sheet'] = str(sheet_path)
        save_json(index_path,index)
        for r in new_records:
            if 'outputs' in r: save_json(Path(r['outputs']['directory'])/'record.json',r)
    if args.json:
        print(json.dumps({'records':records,'engine_load_seconds':engine_seconds},ensure_ascii=False,indent=2))
    else:
        for r in records:
            print(r['path'])
            if r.get('status')=='UNCHANGED':
                print(f"  UNCHANGED since {r['checked_at']}: {r['verdict']}")
                continue
            for item in r.get('pages',[r]):
                diff = item.get('diff')
                if diff:
                    print(f"  CHANGED {'small' if diff['area_fraction']<SMALL_CHANGE else 'large'} ({diff['area_fraction']:.3%}): {item['verdict']}")
                    if diff['area_fraction']<SMALL_CHANGE:
                        for box in diff['regions']: print('  small change at '+','.join(map(str,box)))
                else: print('  '+item['verdict'])
                for f in item['findings']: print(f"  {f['id']} {f['kind']} {f['box']}: {f['detail']}")
                if item.get('template_findings'): print(f"  ({item['template_findings']} repeated template findings hidden)")
                for k,v in item['outputs'].items():
                    if k in ('preview','sheet') and v: print(f'  look: {v}')
                if diff and diff['path']: print('  diff: '+diff['path'])
                if item['findings']: print('  crops: '+str(Path(item['outputs']['directory'])/'crops'))
                print(f"  OCR {item['timing']['ocr']:.3f}s; rest {item['timing']['rest']:.3f}s")
        if pending: print(f'OCR engine load {engine_seconds:.3f}s (shared)')


if __name__=='__main__':
    main()

