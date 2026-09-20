#!/usr/bin/env python3
"""Package final slide module assets into a clean ZIP.

Example:
  python package_slide_assets.py --input-dir ./slide01_assets --output ./slide01_assets.zip
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import zipfile

ALLOWED = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".json", ".csv", ".txt"}
SKIP_PARTS = {"tmp", "temp", "draft", "discarded", "rejected", "montage", "preview"}


def should_include(path: Path) -> bool:
    if not path.is_file() or path.suffix.lower() not in ALLOWED:
        return False
    parts = {p.lower() for p in path.parts}
    return not bool(parts & SKIP_PARTS)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", required=True, help="Folder containing final module assets")
    parser.add_argument("--output", required=True, help="ZIP path to create")
    args = parser.parse_args()

    src = Path(args.input_dir).resolve()
    out = Path(args.output).resolve()
    if not src.is_dir():
        raise SystemExit(f"Input directory not found: {src}")

    files = sorted(p for p in src.rglob("*") if should_include(p))
    if not files:
        raise SystemExit("No final slide assets found to package")

    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()

    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, p.relative_to(src).as_posix())

    print(f"Packaged {len(files)} assets -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
