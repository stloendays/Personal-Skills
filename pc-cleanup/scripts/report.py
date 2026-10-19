r"""Summaries of a scan.py output folder.

    python report.py <out_dir> dirs                 biggest folders at the useful depths
    python report.py <out_dir> dups [N]             duplicate waste grouped by the folders involved
    python report.py <out_dir> topdups [N]          the N largest duplicate groups with paths
    python report.py <out_dir> large [N]            files >= 200 MB
    python report.py <out_dir> pat [N]              version/backup-named files >= 1 MB
    python report.py <out_dir> under <dir> [MB]     subfolders of <dir> (two levels) above MB (default 200)
"""
import json, os, sys, time
from collections import defaultdict

GB = 2 ** 30
out, mode = sys.argv[1], sys.argv[2]
arg = sys.argv[3:]
load = lambda n: json.load(open(os.path.join(out, n), encoding="utf-8"))
NOISE = ("node_modules", "site-packages", "\\Lib\\", ".venv", "\\pkgs\\", "Program Files", "uv-cache", "npm-cache", "pnpm")

if mode == "dirs":
    ds = load("dirs.json")["dir_size"]
    for root, depth, mn in [("C:\\Users\\ASUS", 3, 1), ("C:\\Users\\ASUS\\AppData", 5, 0.5), ("C:\\Program", 2, 1),
                            ("C:\\ProgramData", 2, 1), ("D:", 1, 0.3), ("D:\\Research", 2, 0.5), ("D:\\Tools", 2, 0.5),
                            ("D:\\Download", 2, 0.1)]:
        rows = sorted(((v, k) for k, v in ds.items() if k.startswith(root) and k.count("\\") == depth and v >= mn * GB), reverse=True)
        print(f"--- {root}")
        for v, k in rows[:30]:
            print(f"{v / GB:8.1f} GB  {k}")
elif mode == "under":
    d = load("dirs.json")
    ds, dc = d["dir_size"], d["dir_count"]
    root, mn = arg[0].rstrip("\\"), float(arg[1]) if len(arg) > 1 else 200
    n = root.count("\\")
    rows = sorted(((v, k) for k, v in ds.items() if k.startswith(root + "\\") and k.count("\\") in (n + 1, n + 2) and v > mn * 2**20), reverse=True)
    print(f"{ds.get(root, 0) / GB:.1f} GB {root}  (scan depth is limited; use Get-ChildItem below that)")
    for v, k in rows[:40]:
        print(f"  {v / GB:7.2f} GB {dc[k]:7d} files  {k}")
elif mode == "dups":
    agg = defaultdict(lambda: [0, 0])
    for g in load("dups.json"):
        key = " | ".join(sorted({"\\".join(p.split("\\")[:4]) for p in g["paths"]}))
        agg[key][0] += g["waste"]
        agg[key][1] += 1
    for k, (w, c) in sorted(agg.items(), key=lambda x: -x[1][0])[:int(arg[0]) if arg else 50]:
        print(f"{w / GB:7.2f} GB {c:5d} groups  {k}")
elif mode == "topdups":
    for g in load("dups.json")[:int(arg[0]) if arg else 20]:
        print(f"{g['size'] / 2**20:9.1f} MB x{g['n']} {'verified' if g['verified'] else 'quick-hash'}")
        for p in g["paths"]:
            print("      ", p)
elif mode in ("large", "pat"):
    rows = load("large.json" if mode == "large" else "patterns.json")
    rows = [r for r in rows if mode == "large" or not any(s in r[1] for s in NOISE)]
    for s, p, m in rows[:int(arg[0]) if arg else 80]:
        print(f"{s / 2**20:9.1f} MB {time.strftime('%Y-%m-%d', time.localtime(m))} {p}")
