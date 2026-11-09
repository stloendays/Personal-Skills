"""Put each sentence of LaTeX prose on its own line (advisor convention, 2026-11-09). Text is otherwise unchanged.

    python -I tex_sentence_lines.py IN.tex OUT.tex

Skips longtable bodies, display math (\\[ ... \\]), headings, the title block and comments.
Asserts the whitespace-normalised text is identical, then lists any `. Capital` left mid-line for review.
"""
import re
import sys

src, dst = sys.argv[1:3]
s = open(src, encoding="utf-8").read()

ABBR = re.compile(r"\b(?:Fig|Figs|Eq|Eqs|Ref|Refs|Tab|No|Nos|vs|cf|al|e\.g|i\.e|approx|ca|St|Dr)\.$")
END = re.compile(r"(?<=[.?!])((?:\)|''|\}|\\cite[pt]?\{[^}]*\})*) (?=(?:\\text(?:bf|it)\{)?[A-Z(])")
SKIP = re.compile(r"\s*\\(section|subsection|subsubsection|needspace|title|author|affil|begin|end|bibliography|"
                  r"renewcommand|setlength|usepackage|documentclass|PassOptionsToPackage|geometry|maketitle|label|"
                  r"caption|hline|abstract|bmhead|bibitem)\b|\s*%")


def split_line(line):
    out, last = [], 0
    for m in END.finditer(line):
        word = line[last:m.start()].rsplit(" ", 1)[-1]
        nxt = line[m.end():m.end() + 1]
        # "Fig." "e.g." are not sentence ends; "et al." is one only when a citation and a capitalised word follow
        if ABBR.search(word) and not (word.endswith("al.") and "\\cite" in m.group(1) and nxt.isupper()):
            continue
        out.append(line[last:m.end(1)])
        last = m.end()
    out.append(line[last:])
    return out


res, in_table, in_math = [], False, False
for ln in s.split("\n"):
    if re.match(r"\s*\\begin\{longtable\}", ln):
        in_table = True
    if ln.strip() == r"\[":
        in_math = True
    res.extend([ln] if in_table or in_math or SKIP.match(ln) or len(ln) < 60 else split_line(ln))
    if re.search(r"\\end\{longtable\}", ln):
        in_table = False
    if ln.strip() == r"\]":
        in_math = False
t = "\n".join(res)
assert re.sub(r"\s+", " ", t) == re.sub(r"\s+", " ", s)
open(dst, "w", encoding="utf-8", newline="\n").write(t)
print("lines", s.count("\n") + 1, "->", len(res))
left = re.compile(r".{0,30}[.?!](?:\)|''|\}|\\cite[pt]?\{[^}]*\})* (?:\\text(?:bf|it)\{)?[A-Z(].{0,12}")
for i, ln in enumerate(res):
    if not SKIP.match(ln) and "&" not in ln:
        for m in left.findall(ln):
            print("  review line", i + 1, ascii(m))
