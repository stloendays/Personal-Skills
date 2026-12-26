"""Check a CV .docx against the mechanical rules in references/release-gate.md.

    python check_cv.py CV.docx [--allow excel,location,internships]

Reads the DOCX only and needs no third-party package. Page count, orphan wraps and the
rendered page are checked by check_orphans.py and 50_CV数据库/tools/docx_release.py.
FAIL lines block the release (exit code 1); WARN lines need a look. `--allow` silences a
rule the user has waived for this application.
"""
import argparse
import re
import sys
import zipfile
from collections import Counter, namedtuple
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

Para = namedtuple("Para", "text sizes bullet")  # sizes: explicit point sizes of its visible runs

# rule, pattern, message
FORBIDDEN = [
    ("first-person", r"\b(?:I|[Mm]y|[Ww]e|[Oo]ur)\b(?!/)", "first person"),
    ("first-person", r"我们?(?!国)|本人", "first person"),
    ("selected", r"\bselected\s+(?:projects?|research|experiences?|publications?|awards?)\b", "'Selected' heading"),
    ("typescript", r"\bTypeScript\b", "TypeScript"),
    ("git", r"\bGit\b|\bBash\b|\bShell script(?:s|ing)?\b", "Git / Bash / Shell"),
    ("excel", r"\b(?:Microsoft |MS )?Excel\b", "Excel"),
    ("gpa", r"\bGPA\b|平均分|均分|绩点|\b64/100\b|\b3\.5/4\.0\b", "undergraduate average / GPA"),
    ("module-code", r"\b(?:CHEE|CHEM|MATH|MECH|EEEE)\d{4}\b", "module code"),
    ("incoming", r"\bincoming\b", "'incoming' student"),
    ("ra-title", r"\bResearch Assistant Internship\b", "title must be 'Research Assistant'"),
    ("gateway", r"\bEdge (?:LLM )?Gateway\b|边缘\s*(?:LLM\s*)?网关", "Tony Edge LLM Gateway"),
    ("version", r"\bNH3-FINAL\b|\bv\d+\.\d+\.\d+\b", "internal result version"),
    ("ces-year", r"(?:CaSO_?\{?4|CaSO₄)[^\n]*\b2026\b|(?:Chemical Engineering Science|Chem\. Eng\. Sci\.)\W{0,3}2026\b", "the CES paper is dated 2027"),
    ("skill-level", r"\bPython\s*[|,、]\s*(?:pandas|NumPy|scikit-learn|PyTorch)\b|\bDFT\s*[|,、]\s*VASP\b"
                    r"|\bCFD\s*[|,、]\s*ANSYS Fluent\b", "parent and child skill listed as peers"),
]
CASE_SENSITIVE = {"first-person", "typescript", "git", "excel"}

INTERNSHIPS = {
    "Lubrizol": r"Lubrizol|路博润",
    "Yinjun": r"Yinjun|引君",
    "Lianfeng": r"Lianfeng|联风",
}
LOCATION = r"\b(?:Singapore|Shanghai|Ningbo|China)\b|新加坡|上海|宁波"
CONTACT = r"@|\+65|\+86|linkedin"


def read_docx(path):
    """Return (paragraphs, hyperlink targets) of the document body, tables included."""
    with zipfile.ZipFile(path) as z:
        body = ET.fromstring(z.read("word/document.xml"))
        rels = ET.fromstring(z.read("word/_rels/document.xml.rels"))
    targets = {r.get("Id"): r.get("Target") for r in rels}
    paras = []
    for p in body.iter(W + "p"):
        text, sizes = "", []
        for run in p.iter(W + "r"):
            chunk = "".join(t.text or "" if t.tag == W + "t" else "\t"
                            for t in run.iter() if t.tag in (W + "t", W + "tab"))
            text += chunk
            size = run.find(f"{W}rPr/{W}sz")
            raised = run.find(f"{W}rPr/{W}vertAlign")
            if chunk.strip() and size is not None and raised is None:
                sizes.append(int(size.get(W + "val")) / 2)
        if text.strip():
            bullet = p.find(f"{W}pPr/{W}numPr") is not None or text.lstrip()[0] in "•·▪"
            paras.append(Para(text.strip(), sizes, bullet))
    links = [targets.get(h.get(R + "id"), "") for h in body.iter(W + "hyperlink")]
    return paras, links


def check(paras, links, allow=()):
    """Return [(level, rule, message)] for the given paragraphs and hyperlink targets."""
    out = []

    def add(level, rule, message):
        if rule not in allow:
            out.append((level, rule, message))

    for para in paras:
        for rule, pattern, message in FORBIDDEN:
            m = re.search(pattern, para.text, 0 if rule in CASE_SENSITIVE else re.I)
            if m:
                add("FAIL", rule, f"{message}: ...{para.text[max(0, m.start() - 25):m.end() + 25]}...")

    small = [(min(p.sizes), p.text) for p in paras if p.sizes and min(p.sizes) < 10]
    if small:
        size, sample = min(small)
        add("FAIL", "font-size", f"{len(small)} paragraphs below 10 pt, smallest {size:g} pt: {sample[:50]}")

    contact = next((p.text for p in paras[:6] if re.search(CONTACT, p.text, re.I)), "")
    if re.search(LOCATION, contact):
        add("FAIL", "location", f"location in the contact line: {contact}")
    if any("github.com" in p.text.lower() for p in paras[:6]):
        add("FAIL", "github-header", "GitHub URL in the header")
    if "@" in contact and not any(x.startswith("mailto:") for x in links):
        add("FAIL", "links", "e-mail is not a mailto: link")
    if "linkedin" in contact.lower() and not any(re.match(r"https://\S*linkedin\.com/", x) for x in links):
        add("FAIL", "links", "LinkedIn is not an https link")

    text = "\n".join(p.text for p in paras)
    missing = [name for name, pattern in INTERNSHIPS.items() if not re.search(pattern, text)]
    if missing:
        add("WARN", "internships", "company internship not shown: " + ", ".join(missing))
    if not re.search(r"IELTS\s*7\.0|雅思", text):
        add("WARN", "language", "language line (IELTS 7.0) not found")

    verbs = Counter(m.group(0) for p in paras if p.bullet for m in [re.match(r"[A-Z][a-z]+", p.text.lstrip("•·▪ "))] if m)
    repeated = [f"{v} x{n}" for v, n in verbs.items() if n >= 3]
    if repeated:
        add("WARN", "opening-verbs", "bullets opening with the same word: " + ", ".join(repeated))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("docx", type=Path)
    ap.add_argument("--allow", default="", help="comma-separated rule names to skip")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    findings = check(*read_docx(a.docx), allow=set(filter(None, a.allow.split(","))))
    for level, rule, message in findings:
        print(f"{level} [{rule}] {message}")
    fails = sum(level == "FAIL" for level, _, _ in findings)
    print(f"cv rules: {fails} fail, {len(findings) - fails} warn")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
