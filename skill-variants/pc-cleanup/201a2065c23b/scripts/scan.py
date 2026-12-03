r"""Read-only disk audit: directory sizes, large files, verified duplicate files, version-pattern hits.

    python scan.py --out D:\path\to\disk_audit_YYYYMMDD [--roots C:\Users\ASUS D:\ ...]

Writes dirs.json, dups.json, large.json, patterns.json into --out; summarise with report.py.
Reparse points (junctions, cloud-sync roots) and cloud placeholders are skipped. About 15 min for C:+D:.
"""
import argparse, hashlib, json, os, re, stat, time
from collections import defaultdict

DEFAULT_ROOTS = [r"C:\Users\ASUS", r"C:\.cache", r"C:\common_attachment", r"C:\eSupport", r"C:\inetpub",
                 r"C:\ProgramData", r"C:\Program Files", r"C:\Program Files (x86)", "D:\\"]
SKIP_NAMES = {"System Volume Information", "$RECYCLE.BIN", "$Recycle.Bin", "WindowsApps"}
REPARSE, RECALL, OFFLINE = 0x400, 0x400000, 0x1000
PAT = re.compile(r"(\.bak(\b|[-_.])|bak-\d|backup|_old\b|\bold\b|副本|copy\b|\(\d\)\.|旧版|archive|deprecated|废弃|_v\d+\b| v\d+\b|_v\d+\.)", re.I)
DEPTH = 5


def walk(roots):
    dir_size, dir_count = defaultdict(int), defaultdict(int)
    by_size, large, hits, errors = defaultdict(list), [], [], 0
    for root in roots:
        if not os.path.exists(root):
            continue
        stack = [root]
        while stack:
            d = stack.pop()
            try:
                it = os.scandir(d)
            except OSError:
                errors += 1
                continue
            with it:
                for e in it:
                    if e.name in SKIP_NAMES:
                        continue
                    try:
                        st = e.stat(follow_symlinks=False)
                    except OSError:
                        errors += 1
                        continue
                    attrs = getattr(st, "st_file_attributes", 0)
                    if attrs & REPARSE:
                        continue
                    if stat.S_ISDIR(st.st_mode):
                        stack.append(e.path)
                        continue
                    if attrs & (RECALL | OFFLINE):
                        continue
                    size = st.st_size
                    parts = d.rstrip("\\").split("\\")
                    for i in range(1, min(len(parts), DEPTH + 1) + 1):
                        k = "\\".join(parts[:i])
                        dir_size[k] += size
                        dir_count[k] += 1
                    if size >= 1 << 20:
                        by_size[size].append(e.path)
                    if size >= 200 << 20:
                        large.append((size, e.path, st.st_mtime))
                    if size >= 1 << 20 and PAT.search(e.name):
                        hits.append((size, e.path, st.st_mtime))
    return dir_size, dir_count, by_size, large, hits, errors


def _hash(p, size, full):
    h = hashlib.blake2b(digest_size=16)
    with open(p, "rb") as f:
        if full:
            for b in iter(lambda: f.read(8 << 20), b""):
                h.update(b)
        else:
            h.update(f.read(1 << 20))
            if size > 2 << 20:
                f.seek(size - (1 << 20))
                h.update(f.read(1 << 20))
    return h.hexdigest()


def duplicates(by_size):
    dups = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        quick = defaultdict(list)
        for p in paths:
            try:
                quick[_hash(p, size, False)].append(p)
            except OSError:
                pass
        for ps in quick.values():
            if len(ps) < 2:
                continue
            verified = size >= 50 << 20 or size * (len(ps) - 1) >= 20 << 20
            groups = [ps]
            if verified:
                full = defaultdict(list)
                for p in ps:
                    try:
                        full[_hash(p, size, True)].append(p)
                    except OSError:
                        pass
                groups = [g for g in full.values() if len(g) > 1]
            for g in groups:
                dups.append({"size": size, "n": len(g), "waste": size * (len(g) - 1), "verified": verified, "paths": sorted(g)})
    return sorted(dups, key=lambda x: -x["waste"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--roots", nargs="*", default=DEFAULT_ROOTS)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    dir_size, dir_count, by_size, large, hits, errors = walk(a.roots)
    print(f"walk {time.time() - t0:.0f}s, unreadable entries {errors}", flush=True)
    dups = duplicates(by_size)
    print(f"dups {time.time() - t0:.0f}s, {len(dups)} groups, {sum(d['waste'] for d in dups) / 2**30:.1f} GiB duplicate copies", flush=True)
    w = lambda name, obj: json.dump(obj, open(os.path.join(a.out, name), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    w("dirs.json", {"dir_size": dir_size, "dir_count": dir_count})
    w("dups.json", dups)
    w("large.json", sorted(large, reverse=True))
    w("patterns.json", sorted(hits, reverse=True))
    print("saved to", a.out)


if __name__ == "__main__":
    main()
