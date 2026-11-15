"""End-to-end test for `assist` (download after the user passes a bot check) and `collect --watch`.

Run:  D:\\Tools\\nus-fetch\\.venv\\Scripts\\python.exe D:\\Tools\\nus-fetch\\test_assist.py

A local fake publisher stands in for the real one. Its article page and its PDF link each show a bot-check page
("Just a moment...") first; the check page "passes" by itself after a few seconds (a script sets a cookie and
reloads), standing in for the user. The program must wait, then capture the PDF and file it. Everything runs in a
throwaway folder: NUS_FETCH_HOME and NUS_FETCH_KEYRING point at test slots, so the real profile, cookies and
credentials are never touched. A visible Chrome window opens for a few seconds.
"""
import csv
import os
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRATCH = Path(tempfile.mkdtemp(prefix="nus-fetch-assist-"))
ENV = dict(os.environ, NUS_FETCH_HOME=str(SCRATCH / "home"), NUS_FETCH_KEYRING="nus-fetch-selftest",
           PYTHONIOENCODING="utf-8")
sys.path.insert(0, str(HERE))
from test_collect import make_pdf  # noqa: E402

DOI = "10.9999/nusfetch.assist.1"
PDF = make_pdf([["Assisted download test article", f"doi:{DOI}"], ["Body."]])
CHECK = """<html><head><title>Just a moment...</title></head><body>Checking your browser
<script>setTimeout(() => {{ document.cookie = "{c}=1; path=/"; location.reload(); }}, 4000);</script></body></html>"""
ARTICLE = f"""<html><head><title>Assisted download test article</title>
<meta name="citation_pdf_url" content="/pdf/{DOI}"></head><body>Article <a href="/pdf/{DOI}">View PDF</a></body></html>"""


class Site(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body: bytes, ctype: str):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        ck = self.headers.get("Cookie") or ""
        if self.path.startswith("/article/"):
            if "passA=1" not in ck:
                return self._send(CHECK.format(c="passA").encode(), "text/html")
            return self._send(ARTICLE.encode(), "text/html")
        if self.path.startswith("/pdf/"):
            if "passB=1" not in ck:
                return self._send(CHECK.format(c="passB").encode(), "text/html")
            return self._send(PDF, "application/pdf")
        self.send_response(404)
        self.end_headers()


def run(*args, timeout=180):
    r = subprocess.run([str(HERE / ".venv" / "Scripts" / "python.exe"), str(HERE / "nus_fetch.py"), *args],
                       env=ENV, capture_output=True, text=True, encoding="utf-8", timeout=timeout)
    print(r.stdout[-3000:], r.stderr[-2000:])
    return r


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Site)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    out = SCRATCH / "out"

    # 1. assist: two bot checks on the way, both passed "by the user"; the PDF lands in out/ with a manifest row
    r = run("assist", DOI, "-o", str(out), "--check-timeout", "60",
            "--url-template", f"http://127.0.0.1:{port}/article/{{doi}}")
    rows = list(csv.DictReader((out / "manifest.csv").open(encoding="utf-8-sig")))
    assert r.returncode == 0, r.returncode
    assert rows and rows[-1]["status"] == "ok" and rows[-1]["route"].startswith("assist:"), rows
    assert (out / rows[-1]["file"]).read_bytes() == PDF
    assert rows[-1]["doi_in_pdf"] == "True"
    print("assist OK:", rows[-1]["file"])

    # 2. collect --watch: a pending manual row; the PDF appears in the download folder while it watches
    out2, src = SCRATCH / "out2", SCRATCH / "downloads"
    out2.mkdir()
    src.mkdir()
    with (out2 / "manifest.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["time", "doi", "status", "route", "file", "pages", "doi_in_pdf",
                                          "title_overlap", "sha256", "landing_url", "title", "note"])
        w.writeheader()
        w.writerow({"doi": DOI, "status": "manual", "title": "Assisted download test article"})

    def drop():
        time.sleep(6)
        (src / "download.pdf.crdownload").write_bytes(PDF[:100])
        time.sleep(1)
        (src / "download.pdf.crdownload").rename(src / "some_name.pdf")
        (src / "some_name.pdf").write_bytes(PDF)

    threading.Thread(target=drop, daemon=True).start()
    r = run("collect", "-o", str(out2), "--src", str(src), "--watch", "--watch-minutes", "1", "--move")
    rows = list(csv.DictReader((out2 / "manifest.csv").open(encoding="utf-8-sig")))
    assert rows[-1]["status"] == "ok" and rows[-1]["doi"] == DOI, rows
    assert not (src / "some_name.pdf").exists()
    print("collect --watch OK:", rows[-1]["file"])
    srv.shutdown()
    print("ALL PASSED  scratch:", SCRATCH)


if __name__ == "__main__":
    main()
