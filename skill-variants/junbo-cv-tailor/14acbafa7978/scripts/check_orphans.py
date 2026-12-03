"""Flag orphan wraps in a rendered CV PDF.

An orphan wrap is a paragraph whose last wrapped line carries only a short
tail (one word or a few characters) under a full previous line, e.g. a lone
"Sensor" on its own line. Usage:

    python check_orphans.py CV.pdf [--ratio 0.30]

Exit code 1 when any orphan is found.
"""
import sys
from collections import defaultdict

import pdfplumber


def lines_of(page):
    rows = defaultdict(list)
    for ch in page.chars:
        if ch["text"].strip():
            rows[round(ch["top"])].append(ch)
    out = []
    for top in sorted(rows):
        chs = sorted(rows[top], key=lambda c: c["x0"])
        out.append({
            "top": top,
            "x0": chs[0]["x0"],
            "x1": chs[-1]["x1"],
            "size": max(c["size"] for c in chs),
            "text": "".join(c["text"] for c in chs),
        })
    merged = []  # merge sub/superscript rows into their baseline row
    for ln in out:
        if merged and abs(ln["top"] - merged[-1]["top"]) <= 3:
            m = merged[-1]
            m["x0"], m["x1"] = min(m["x0"], ln["x0"]), max(m["x1"], ln["x1"])
            m["text"] += ln["text"]
            m["size"] = max(m["size"], ln["size"])
        else:
            merged.append(dict(ln))
    return merged


def main(path, ratio=0.30):
    bad = []
    with pdfplumber.open(path) as pdf:
        for pno, page in enumerate(pdf.pages, 1):
            ls = lines_of(page)
            if not ls:
                continue
            left = min(l["x0"] for l in ls)
            right = max(l["x1"] for l in ls)
            width = right - left
            for prev, cur in zip(ls, ls[1:]):
                pitch = cur["top"] - prev["top"]
                full_prev = prev["x1"] >= right - 0.06 * width
                short_cur = (cur["x1"] - cur["x0"]) < ratio * width
                continuation = (pitch <= 1.6 * prev["size"]
                                and not cur["text"].startswith("•")
                                and abs(cur["size"] - prev["size"]) < 0.6)
                if full_prev and short_cur and continuation:
                    bad.append((pno, prev["text"][-25:], cur["text"]))
    for pno, tail, orphan in bad:
        print(f"ORPHAN p{pno}: ...{tail} / {orphan}")
    print("orphans:", len(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    args = sys.argv[1:]
    r = float(args[args.index("--ratio") + 1]) if "--ratio" in args else 0.30
    sys.exit(main(args[0], r))
