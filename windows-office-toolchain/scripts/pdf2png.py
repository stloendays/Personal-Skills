import sys, os
import pypdfium2 as pdfium
src, outdir = sys.argv[1], sys.argv[2]
scale = float(sys.argv[3]) if len(sys.argv) > 3 else 1.3
pages = sys.argv[4] if len(sys.argv) > 4 else None  # e.g. "1-3,7"
os.makedirs(outdir, exist_ok=True)
pdf = pdfium.PdfDocument(src)
n = len(pdf)
sel = set(range(n))
if pages:
    sel = set()
    for part in pages.split(","):
        if "-" in part:
            a, b = part.split("-"); sel |= set(range(int(a)-1, min(n, int(b))))
        else:
            sel.add(int(part)-1)
for i in sorted(sel):
    if i < 0 or i >= n: continue
    img = pdf[i].render(scale=scale).to_pil()
    img.save(os.path.join(outdir, f"page-{i+1:03d}.png"))
print(f"rendered {len(sel)} of {n} pages to {outdir}")
