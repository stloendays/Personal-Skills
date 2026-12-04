"""Flag the habits the user keeps correcting in a Chinese report, reply or advisor message.

Usage:
    cfpy reply_lint.py <file.md>            # a draft reply, report or message
    cfpy reply_lint.py - < draft.md         # from stdin
    cfpy reply_lint.py <file> --advisor     # text the user will forward to the advisor
    cfpy reply_lint.py <file> --max-chars 400

Prints one line per finding (line number, rule, excerpt) and exits 1 when anything is flagged.
Code blocks and inline code are skipped. The rules come from the user's corrections recorded in
junbo-reporting, GLOBAL_MEMORY.md and the Codex-Guidance reviews; each is a prompt to reread the
sentence, not an automatic rewrite.
"""
import re
import sys

HEDGES = ["可能", "或许", "也许", "大概", "似乎", "暂时还不能", "还不能说明", "只能算", "初步", "仅供参考",
          "有待进一步", "尚不清楚", "不排除", "一定程度上"]
TAIL_WORDS = ["注意事项", "风险", "局限", "限制", "需要注意", "值得注意的是", "caveat", "limitation", "Limitations"]
NARRATION = ["我首先", "我先", "接下来我", "我将", "让我", "我会先", "下面我", "我已经开始"]
ADVISOR_JARGON = ["冻结", "口径", "哈希", "SHA", "smoke test", "预注册", "pre-regist", "worktree", "commit"]
INTERNAL_CODE = re.compile(r"(?<![A-Za-z0-9])[A-Z]{1,2}\d{1,3}[a-z]?(?![A-Za-z0-9])")
ENGLISH_RUN = re.compile(r"(?:[A-Za-z][A-Za-z'\-]*[ ,]+){8,}[A-Za-z]")
REL_PATH = re.compile(r"(?<![A-Za-z]:)(?<![\w/\\])(?:~[/\\]|\.{1,2}[/\\])[^\s)>\]。，；：、）]+")
NOT_BUT = re.compile(r"不是[^。；\n]{1,30}而是")


def strip_code(lines):
    out, fenced = [], False
    for line in lines:
        if line.lstrip().startswith("```"):
            fenced = not fenced
            out.append("")
            continue
        out.append("" if fenced else re.sub(r"`[^`]*`", "", line))
    return out


def lint(text, advisor, max_chars):
    raw = text.splitlines()
    lines = strip_code(raw)
    found = []

    def add(n, rule, s):
        found.append((n, rule, s.strip()[:70]))

    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        for w in HEDGES:
            if w in line:
                add(n, f"hedge:{w}", line)
        for w in NARRATION:
            if w in line:
                add(n, f"narration:{w}", line)
        m = ENGLISH_RUN.search(line)
        if m and not re.search(r"https?://", line):
            add(n, "english_sentence", m.group(0))
        for m in REL_PATH.finditer(line):
            add(n, "relative_path", m.group(0))
        if NOT_BUT.search(line):
            add(n, "not_x_but_y", line)
        if advisor:
            for w in ADVISOR_JARGON:
                if w.lower() in line.lower():
                    add(n, f"advisor_jargon:{w}", line)
            for m in INTERNAL_CODE.finditer(line):
                add(n, "internal_code", m.group(0))

    paras = [p for p in re.split(r"\n\s*\n", "\n".join(lines)) if p.strip()]
    if paras:
        first, last = paras[0], paras[-1]
        if not re.search(r"\d", first):
            add(1, "no_number_in_lead", first.splitlines()[0])
        if len(paras) > 1 and any(w in last for w in TAIL_WORDS):
            start = "\n".join(lines).rfind(last.strip()[:20])
            add("\n".join(lines)[:start].count("\n") + 1, "risk_tail", last.splitlines()[0])
    body = re.sub(r"\s", "", "\n".join(lines))
    if max_chars and len(body) > max_chars:
        add(1, f"too_long:{len(body)}>{max_chars}", paras[0].splitlines()[0] if paras else "")
    return found


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    src = argv[1]
    advisor = "--advisor" in argv
    max_chars = int(argv[argv.index("--max-chars") + 1]) if "--max-chars" in argv else 0
    text = sys.stdin.read() if src == "-" else open(src, encoding="utf-8").read()
    found = lint(text, advisor, max_chars)
    for n, rule, s in found:
        print(f"{n:>4}  {rule:<28} {s}")
    print(f"{len(found)} finding(s)")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main(sys.argv)
