import sys, pypdfium2 as pdfium
sys.stdout.reconfigure(encoding="utf-8")
pdf = pdfium.PdfDocument(sys.argv[1])
texts = [pdf[i].get_textpage().get_text_range().replace("\r", "").replace("\n", "") for i in range(len(pdf))]
for needle in sys.argv[2:]:
    pages = [str(i + 1) for i, t in enumerate(texts) if needle in t]
    print(f"{needle!r}: pages {','.join(pages) or 'NOT FOUND'}")
