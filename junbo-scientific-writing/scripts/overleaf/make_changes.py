"""Turn OLD -> NEW into a minimal CodeMirror change list [[from, to, insert], ...] against OLD (JSON on stdout file)."""
import difflib
import hashlib
import json
import re
import sys

old = open(sys.argv[1], encoding="utf-8").read()
new = open(sys.argv[2], encoding="utf-8").read()
a, b = old.split("\n"), new.split("\n")
pos, p = [], 0
for t in a:
    pos.append(p)
    p += len(t) + 1
pos.append(p)
ch = []
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if op == "equal":
        continue
    # refine each changed hunk character by character (hunks are one paragraph, so this stays fast)
    sa = "".join(x + "\n" for x in a[i1:i2])
    sb = "".join(x + "\n" for x in b[j1:j2])
    base = pos[i1]
    for o2, k1, k2, l1, l2 in difflib.SequenceMatcher(None, sa, sb, autojunk=False).get_opcodes():
        if o2 != "equal":
            ch.append([base + k1, base + k2, sb[l1:l2]])
# the last line carries no trailing newline in the file
if ch and ch[-1][1] > len(old):
    raise SystemExit("change runs past the end of the file")
# replay
out, last = [], 0
for f, t, ins in ch:
    out.append(old[last:f]); out.append(ins); last = t
out.append(old[last:])
assert "".join(out) == new
sha = lambda s: hashlib.sha256(s.encode()).hexdigest()
json.dump({"old": sha(old), "new": sha(new), "changes": ch}, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False)
print(len(ch), "changes;", sum(len(c[2]) for c in ch), "chars inserted;", sha(new)[:16])
