"""Regression tests for `collect` (manual-download filing).

Run:  D:\\Tools\\nus-fetch\\.venv\\Scripts\\python.exe D:\\Tools\\nus-fetch\\test_collect.py

Everything happens in a throwaway folder: NUS_FETCH_HOME points there and NUS_FETCH_KEYRING at the
nus-fetch-selftest slot, so the real credentials and Chrome profile are never touched. CrossRef is stubbed.
"""
import csv
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRATCH = Path(tempfile.mkdtemp(prefix="nus-fetch-test-"))
os.environ["NUS_FETCH_HOME"] = str(SCRATCH / "home")
os.environ["NUS_FETCH_KEYRING"] = "nus-fetch-selftest"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nus_fetch as nf  # noqa: E402

assert nf.KEYRING_SERVICE == "nus-fetch-selftest" and nf.HOME == SCRATCH / "home"

JANSSENS = "10.1016/j.jcat.2006.03.008"
OVERBURY = "10.1016/j.jcat.2006.04.018"
J_TITLE = "Relation between nanoscale Au particle structure and activity for CO oxidation on supported gold catalysts"
O_TITLE = "Evaluation of the Au size effect: CO oxidation catalyzed by Au/TiO2"
SD = "https://www-sciencedirect-com.libproxy1.nus.edu.sg/science/article/pii/{}?via%3Dihub"
J_PII, O_PII = "S0021951706000972", "S0021951706001436"
J_FILE, O_FILE = f"1-s2.0-{J_PII}-main.pdf", f"1-s2.0-{O_PII}-main.pdf"
# Overbury's text uses nearly every word of Janssens' title: the old collect scored it 0.9 and filed it there.
O_BODY = ["The relation between particle structure and catalytic activity of supported gold",
          "catalysts for oxidation of CO is examined on Au/TiO2."]


def make_pdf(pages: list[list[str]]) -> bytes:
    """Minimal PDF (Helvetica, one text line per string) that pypdf can extract."""
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", None, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for lines in pages:
        esc = [s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") for s in lines]
        stream = "BT /F1 10 Tf 14 TL 40 760 Td " + " ".join(f"({s}) Tj T*" for s in esc) + " ET"
        objs.append(f"<< /Length {len(stream.encode('latin-1'))} >>\nstream\n{stream}\nendstream")
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents {len(objs)} 0 R "
                    "/Resources << /Font << /F1 3 0 R >> >> >>")
        kids.append(len(objs))
    objs[1] = f"<< /Type /Pages /Kids [{' '.join(f'{k} 0 R' for k in kids)}] /Count {len(kids)} >>"
    out, offs = bytearray(b"%PDF-1.4\n"), []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += f"{i} 0 obj\n{o}\nendobj\n".encode("latin-1")
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    out += "".join(f"{x:010d} 00000 n \n" for x in offs).encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def janssens_pdf(doi_page: int | None = 0) -> bytes:
    pages = [["Relation between nanoscale Au particle structure and activity",
              "for CO oxidation on supported gold catalysts", "G.J. Janssens et al."], ["Results and discussion."], ["Conclusions."]]
    if doi_page is not None:
        pages[doi_page].append(f"doi:{JANSSENS}")
    return make_pdf(pages)


def overbury_pdf(with_doi: bool = True, cites_janssens: bool = False) -> bytes:
    p1 = [O_TITLE, "S.H. Overbury et al.", *O_BODY]
    if with_doi:
        p1.append(f"0021-9517/$ - see front matter. doi:{OVERBURY}")
    refs = ["References", f"[1] G.J. Janssens, J. Catal. 240 (2006) 108, doi:{JANSSENS}" if cites_janssens else
            "[1] G.J. Janssens, J. Catal. 240 (2006) 108."]
    return make_pdf([p1, ["Experimental."], refs])


class CollectTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(dir=SCRATCH))
        self.src, self.out = self.root / "Downloads", self.root / "pdf"
        self.src.mkdir()
        self.out.mkdir()
        nf.crossref = lambda doi: {"title": {JANSSENS: J_TITLE, OVERBURY: O_TITLE}.get(doi, doi), "year": 2006,
                                   "author": {JANSSENS: "Janssens", OVERBURY: "Overbury"}.get(doi, "X"),
                                   "journal": "J. Catal.", "publisher": "Elsevier"}

    def pending(self, doi, title, landing=""):
        nf.write_row(self.out, {"time": "2026-10-06T12:10:23", "doi": doi, "status": "manual", "title": title,
                                "landing_url": landing})

    def put(self, name, data, age):
        p = self.src / name
        p.write_bytes(data)
        t = time.time() - age
        os.utime(p, (t, t))

    def collect(self):
        nf.main(["collect", "-o", str(self.out), "--src", str(self.src), "--hours", "48"])
        with (self.out / "manifest.csv").open(encoding="utf-8-sig", newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["status"] == "ok"]
        return {r["doi"]: (r["note"].rsplit("来自 ", 1)[-1], r["doi_in_pdf"]) for r in rows}

    def test_elsevier_swap_2026_10_06(self):
        """The exact failure: Overbury's file (newest) was filed as Janssens, Janssens' file left over."""
        self.pending(JANSSENS, J_TITLE, SD.format(J_PII))
        self.pending(OVERBURY, O_TITLE, SD.format(O_PII))
        self.put(O_FILE, overbury_pdf(), age=60)
        self.put(J_FILE, janssens_pdf(), age=600)
        got = self.collect()
        self.assertEqual(got, {JANSSENS: (J_FILE, "True"), OVERBURY: (O_FILE, "True")})

    def test_printed_doi_decides_on_any_page(self):
        """Generic file names, Janssens' DOI only on page 3, Overbury's reference list cites Janssens."""
        self.pending(JANSSENS, J_TITLE)
        self.pending(OVERBURY, O_TITLE)
        self.put("article (1).pdf", overbury_pdf(cites_janssens=True), age=60)
        self.put("article.pdf", janssens_pdf(doi_page=2), age=600)
        got = self.collect()
        self.assertEqual(got, {JANSSENS: ("article.pdf", "True"), OVERBURY: ("article (1).pdf", "True")})

    def test_doi_of_other_pending_never_goes_elsewhere(self):
        """Only Janssens is pending: Overbury's file prints a non-pending DOI and must not be filed by title."""
        self.pending(JANSSENS, J_TITLE, SD.format(J_PII))
        self.put("download.pdf", overbury_pdf(), age=60)
        self.assertEqual(self.collect(), {})

    def test_pii_when_no_doi_printed(self):
        self.pending(JANSSENS, J_TITLE, SD.format(J_PII))
        self.pending(OVERBURY, O_TITLE, SD.format(O_PII))
        self.put(O_FILE, overbury_pdf(with_doi=False), age=60)
        self.put(J_FILE, janssens_pdf(doi_page=None), age=600)
        got = self.collect()
        self.assertEqual(got, {JANSSENS: (J_FILE, "False"), OVERBURY: (O_FILE, "False")})

    def test_title_best_pair_not_first_match(self):
        """No DOI, no PII: the newest file scores 0.9 on Janssens but 1.0 on Overbury; best pair wins."""
        self.pending(JANSSENS, J_TITLE)
        self.pending(OVERBURY, O_TITLE)
        self.put("a.pdf", overbury_pdf(with_doi=False), age=60)
        self.put("b.pdf", janssens_pdf(doi_page=None), age=600)
        got = self.collect()
        self.assertEqual(got, {JANSSENS: ("b.pdf", "False"), OVERBURY: ("a.pdf", "False")})

    def test_title_not_used_against_row_with_other_pii(self):
        """An Elsevier file whose PII matches no pending row is not filed by title onto a row with a known PII."""
        self.pending(JANSSENS, J_TITLE, SD.format(J_PII))
        self.put("1-s2.0-S0021951706009999-main.pdf", janssens_pdf(doi_page=None), age=60)
        self.assertEqual(self.collect(), {})


if __name__ == "__main__":
    print(f"scratch: {SCRATCH}")
    unittest.main(verbosity=2)
