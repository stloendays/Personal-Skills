"""Copy a docx with its large embedded images downscaled and re-encoded as JPEG, for size-limited uploads
(Tencent Docs 10 MB per file, Notion free workspace 5 MiB per attachment, mail attachments).

    <venv python> shrink_docx.py IN.docx OUT.docx [--max-width 1800] [--quality 84] [--min-bytes 150000]

The source docx is never changed. Images smaller than --min-bytes are left as they are. Transparent images are put
on white before JPEG encoding. The relationship targets and [Content_Types].xml are rewritten for the new names.
Verified 2026-10-26: an 18 MB manuscript (16 figures at 600 dpi) became 3.3 MB, and its WPS PDF 4.7 MB with
figures still legible at 160 % zoom. Export the PDF from the shrunk copy with render_docx.ps1, then look at a
figure page before uploading.
"""
import argparse
import io
import re
import zipfile

from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--max-width", type=int, default=1800)
ap.add_argument("--quality", type=int, default=84)
ap.add_argument("--min-bytes", type=int, default=150_000)
args = ap.parse_args()
assert args.src != args.dst, "write a new file; the source docx stays untouched"

zin = zipfile.ZipFile(args.src)
items = {n: zin.read(n) for n in zin.namelist()}
renamed = {}
for name in list(items):
    if not (name.startswith("word/media/") and name.lower().endswith((".png", ".jpg", ".jpeg"))):
        continue
    if len(items[name]) < args.min_bytes:
        continue
    im = Image.open(io.BytesIO(items[name]))
    if im.width > args.max_width:
        im = im.resize((args.max_width, round(im.height * args.max_width / im.width)), Image.LANCZOS)
    if im.mode in ("RGBA", "LA", "P"):
        rgba = im.convert("RGBA")
        im = Image.new("RGB", rgba.size, (255, 255, 255))
        im.paste(rgba, mask=rgba.split()[-1])
    buf = io.BytesIO()
    im.convert("RGB").save(buf, "JPEG", quality=args.quality, optimize=True)
    new = re.sub(r"\.(png|jpe?g)$", ".jpeg", name, flags=re.I)
    del items[name]
    items[new] = buf.getvalue()
    renamed[name.rsplit("/", 1)[-1]] = new.rsplit("/", 1)[-1]

for name in list(items):
    if name.endswith(".rels") or name == "[Content_Types].xml":
        s = items[name].decode("utf-8")
        for old, new in renamed.items():
            s = s.replace("media/" + old + '"', "media/" + new + '"')
        if name == "[Content_Types].xml" and 'Extension="jpeg"' not in s:
            s = s.replace("<Default ", '<Default Extension="jpeg" ContentType="image/jpeg"/><Default ', 1)
        items[name] = s.encode("utf-8")

with zipfile.ZipFile(args.dst, "w", zipfile.ZIP_DEFLATED) as z:
    for name, data in items.items():
        z.writestr(name, data)
print(f"{len(renamed)} images re-encoded -> {args.dst}")
