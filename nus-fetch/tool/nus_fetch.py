"""nus-fetch: download papers through the NUS Libraries EZproxy login.

Sign-in is automatic: the NUS-ID and password the user saved with `setup` are read from Windows
Credential Manager and typed into the NUS ADFS page only; MFA is confirmed by the user on the phone.
Each DOI is resolved through https://libproxy1.nus.edu.sg/login?url=https://doi.org/<doi>, the PDF is
taken from the publisher page, ScienceDirect via the Elsevier API when a key is saved, and open-access
copies (OpenAlex) are the fallback. Bot-check pages are never automated; they go to manual / collect.

Commands:
  setup                      save your NUS-ID and password in Windows Credential Manager
  setup-elsevier             save an Elsevier API key (ScienceDirect PDFs via the official API)
  forget --yes               delete the saved NUS-ID and password
  login                      open Chrome at the NUS login and wait until signed in
  status                     check whether the saved EZproxy session still works
  fetch DOI ... [-f FILE]    download PDFs (DOIs or doi.org links, or a file of them)
  manual / collect           open bot-checked articles in your browser / file the PDFs you saved
  find "query" [-n 10]       search OpenAlex and download the hits
  search "query"             OpenAlex search, prints DOI / year / venue / citations
"""
from __future__ import annotations

import argparse
import getpass
import csv
import hashlib
import io
import json
import logging
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urljoin, urlparse

import requests
from playwright.sync_api import Error as PWError
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

logging.getLogger("pypdf").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parent
# NUS_FETCH_HOME / NUS_FETCH_KEYRING point tests at a throwaway profile and credential slot.
HOME = Path(os.environ.get("NUS_FETCH_HOME") or ROOT)
PROFILE = HOME / "profile"
COOKIES = HOME / "state" / "cookies.json"
PROXY = "https://libproxy1.nus.edu.sg"
PROXY_SUFFIX = ".libproxy1.nus.edu.sg"
LOGIN_PROBE = f"{PROXY}/login?url=https://www.nature.com/"
UA = "nus-fetch/0.1 (academic use)"
PII_RE = re.compile(r"/pii/([A-Z0-9]{10,20})", re.I)
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"'<>,;]+", re.I)
AUTH_MARKERS = ("login.libproxy1.nus.edu.sg", "vafs.nus.edu.sg", "/adfs/", "login.microsoftonline.com",
                "proxylogin", "idp.nus.edu.sg")
ADFS_RE = re.compile(r"^https://vafs\.u\.nus\.edu/adfs/", re.I)
GATE_HOSTS = {"libproxy1.nus.edu.sg", "login.libproxy1.nus.edu.sg"}
KEYRING_SERVICE = os.environ.get("NUS_FETCH_KEYRING") or "nus-fetch"
KEYRING_ID_SLOT = "__nus_id__"
KEYRING_ELSEVIER_SLOT = "__elsevier_api_key__"
BOT_TITLES = ("just a moment", "attention required", "请稍候", "are you a robot", "verify you are human")
BOT_URLS = ("cra_js_challenge", "/cdn-cgi/challenge", "captcha", "hcaptcha", "perimeterx")

for s in (sys.stdout, sys.stderr):
    try:
        s.reconfigure(encoding="utf-8")
    except Exception:
        pass


def say(msg: str) -> None:
    print(msg, flush=True)


# ---------------------------------------------------------------- URL helpers
def norm_doi(s: str) -> str | None:
    s = s.strip()
    # A whole argument that is a DOI keeps SICI characters such as <>; (old Wiley DOIs).
    whole = re.sub(r"^(https?://)?(dx\.)?doi\.org/|^doi:\s*", "", s, flags=re.I)
    if re.fullmatch(r"10\.\d{4,9}/\S+", whole):
        return requests.utils.unquote(whole).lower()
    m = DOI_RE.search(s)
    if not m:
        return None
    return m.group(0).rstrip(".)]}").lower()


def host_of(url: str) -> str:
    return (urlparse(url).hostname or "").lower()


def is_proxied(url: str) -> bool:
    h = host_of(url)
    return h.endswith(PROXY_SUFFIX) and not h.startswith("login.")


def is_auth(url: str) -> bool:
    u = url.lower()
    return any(m in u for m in AUTH_MARKERS) or (host_of(url) == "libproxy1.nus.edu.sg" and "/login" in u)


def original_host(url: str) -> str:
    """pubs-acs-org.libproxy1.nus.edu.sg -> pubs.acs.org (EZproxy HttpsHyphens encoding)."""
    h = host_of(url)
    if not h.endswith(PROXY_SUFFIX):
        return h
    enc = h[: -len(PROXY_SUFFIX)]
    return enc.replace("--", "\0").replace("-", ".").replace("\0", "-")


def to_proxy(url: str) -> str:
    if is_proxied(url) or not url.startswith("http") or host_of(url) in ("127.0.0.1", "localhost"):
        return url
    p = urlparse(url)
    enc = (p.hostname or "").replace("-", "--").replace(".", "-")
    return p._replace(scheme="https", netloc=enc + PROXY_SUFFIX).geturl()


# ---------------------------------------------------------------- metadata
def crossref(doi: str) -> dict:
    try:
        r = requests.get(f"https://api.crossref.org/works/{quote(doi)}", headers={"User-Agent": UA}, timeout=20)
        if r.ok:
            m = r.json()["message"]
            year = None
            for k in ("published-print", "published-online", "issued", "created"):
                parts = (m.get(k) or {}).get("date-parts") or [[None]]
                if parts[0] and parts[0][0]:
                    year = parts[0][0]
                    break
            authors = m.get("author") or []
            return {
                "title": " ".join(m.get("title") or [""]).strip(),
                "year": year,
                "author": (authors[0].get("family") or authors[0].get("name") or "") if authors else "",
                "journal": " ".join(m.get("container-title") or [""]).strip(),
                "publisher": m.get("publisher", ""),
            }
    except Exception:
        pass
    return {"title": "", "year": None, "author": "", "journal": "", "publisher": ""}


def file_name(meta: dict, doi: str) -> str:
    title = re.sub(r"<[^>]+>", "", meta.get("title") or "")
    title = re.sub(r"[^\w\s-]", "", title, flags=re.U)
    title = re.sub(r"\s+", " ", title).strip()[:80].rstrip()
    author = re.sub(r"[^\w-]", "", meta.get("author") or "", flags=re.U)
    parts = [p for p in (author, str(meta.get("year") or ""), title) if p]
    return ("_".join(parts) if parts else re.sub(r"[^\w.-]", "_", doi)) + ".pdf"


# ---------------------------------------------------------------- PDF checks
def check_pdf(data: bytes, doi: str, title: str) -> dict:
    out = {"pages": 0, "doi_in_pdf": False, "title_overlap": 0.0}
    try:
        rd = PdfReader(io.BytesIO(data))
        out["pages"] = len(rd.pages)
        text = " ".join((rd.pages[i].extract_text() or "") for i in range(min(2, len(rd.pages)))).lower()
    except Exception:
        return out
    flat = re.sub(r"\s+", "", text)
    out["doi_in_pdf"] = doi.lower() in flat
    out["title_overlap"] = title_overlap(text, title)
    return out


def title_overlap(text: str, title: str) -> float:
    """Share of the title's words (4+ letters) that occur in the lower-cased text."""
    words = re.findall(r"[a-z]{4,}", title.lower())
    return round(sum(w in text for w in words) / len(words), 2) if words else 0.0


def pdf_pages(data: bytes) -> list[str]:
    try:
        return [(pg.extract_text() or "").lower() for pg in PdfReader(io.BytesIO(data)).pages]
    except Exception:
        return []


def printed_doi(pages: list[str], known) -> str | None:
    """The DOI a PDF prints for itself, searched page by page through the whole file.

    The first page that shows any DOI decides; reference lists on later pages never override it.
    On that page a known (pending) DOI wins over other DOI-shaped strings such as supporting-information
    links; otherwise the first DOI-shaped string is returned. A known DOI may be split by line breaks, but
    must not run on into a longer DOI (10.1016/j.x.2006.04.01 does not match 10.1016/j.x.2006.04.018)."""
    for text in pages:
        hits = []
        for d in known:
            pat = r"\s*".join(map(re.escape, d)) + r"(?![a-z0-9]|[./_\-()][a-z0-9])"
            m = re.search(pat, text)
            if m:
                hits.append((m.start(), -len(d), d))
        if hits:
            return min(hits)[2]
        m = DOI_RE.search(text)
        if m:
            return m.group(0).rstrip(".)]}")
    return None


# ---------------------------------------------------------------- credentials
def load_creds() -> tuple[str, str] | None:
    """NUS-ID and password from Windows Credential Manager (DPAPI, bound to this Windows user)."""
    try:
        import keyring
        uid = keyring.get_password(KEYRING_SERVICE, KEYRING_ID_SLOT)
        pwd = keyring.get_password(KEYRING_SERVICE, uid) if uid else None
        return (uid, pwd) if uid and pwd else None
    except Exception:
        return None


# ---------------------------------------------------------------- browser
class Browser:
    def __init__(self, headless: bool):
        self._gate_clicked = 0.0
        self._submits = 0
        self._auth_failed = False
        self._said: set[str] = set()
        self.pw = sync_playwright().start()
        PROFILE.mkdir(parents=True, exist_ok=True)
        try:
            self.ctx = self.pw.chromium.launch_persistent_context(
                str(PROFILE), channel="chrome", headless=headless, accept_downloads=True,
                viewport=None if not headless else {"width": 1400, "height": 900})
        except PWError as e:
            self.pw.stop()
            if "ProcessSingleton" in str(e) or "lock" in str(e).lower():
                sys.exit("另一个 nus-fetch 正在使用浏览器资料夹，请先关掉它的 Chrome 窗口。")
            raise
        self._load_cookies()
        self.page = self.ctx.pages[0] if self.ctx.pages else self.ctx.new_page()

    def _load_cookies(self) -> None:
        if not COOKIES.exists():
            return
        try:
            now = time.time()
            ck = []
            for c in json.loads(COOKIES.read_text(encoding="utf-8")):
                if c.get("expires", -1) not in (-1, None) and c["expires"] < now:
                    continue
                if c.get("expires") in (-1, None):
                    c.pop("expires", None)
                ck.append(c)
            if ck:
                self.ctx.add_cookies(ck)
        except Exception:
            pass

    def save_cookies(self) -> None:
        COOKIES.parent.mkdir(parents=True, exist_ok=True)
        COOKIES.write_text(json.dumps(self.ctx.cookies(), indent=0), encoding="utf-8")

    def close(self) -> None:
        try:
            self.save_cookies()
            self.ctx.close()
        finally:
            self.pw.stop()

    def goto(self, url: str, settle: float = 30) -> str:
        try:
            self.page.goto(url, wait_until="domcontentloaded", timeout=60000)
        except PWError as e:
            if "Download is starting" not in str(e) and "ERR_ABORTED" not in str(e):
                raise
        return self.settle(settle)

    def say_once(self, key: str, msg: str) -> None:
        if key not in self._said:
            self._said.add(key)
            say(msg)

    def auto_auth(self) -> None:
        """Pick "NUS Current Student" on the library gate; fill the NUS ADFS form from the saved credentials."""
        url = self.page.url
        try:
            if host_of(url) in GATE_HOSTS:
                btn = self.page.get_by_role("button", name=re.compile(r"NUS Current Student", re.I))
                if btn.count() and btn.first.is_visible() and time.time() - self._gate_clicked > 8:
                    self._gate_clicked = time.time()
                    self.say_once("gate", "  自动选择 NUS Current Student")
                    btn.first.click()
            elif ADFS_RE.match(url):
                self._fill_adfs()
        except PWError:
            pass

    def _fill_adfs(self) -> None:
        pg = self.page
        err = pg.locator("#errorText, #error, .error-message").filter(visible=True)
        if err.count() and err.first.inner_text().strip():
            if not self._auth_failed:
                self._auth_failed = True
                say(f"  NUS 登录报错：{err.first.inner_text().strip()[:200]}；已停止自动填写，请在窗口里处理或运行 setup 更新密码。")
            return
        pw_box = pg.locator("input[type='password']").filter(visible=True)
        if not pw_box.count():
            self.say_once("mfa", "  等待 MFA：请在手机 / 验证器上确认。")
            return
        if self._auth_failed or self._submits >= 2:
            return
        creds = load_creds()
        if not creds:
            self.say_once("nocreds", "  未保存 NUS 账号密码（运行 setup 保存），请在窗口里手动登录。")
            return
        uid, pwd = creds
        user_box = pg.locator("#userNameInput, input[name='UserName'], input[type='email']").filter(visible=True)
        if user_box.count() and user_box.first.input_value() != uid:
            user_box.first.fill(uid)
        pw_box.first.fill(pwd)
        submit = pg.locator("#submitButton, button[type='submit'], input[type='submit']").filter(visible=True)
        if submit.count():
            submit.first.click()
        else:
            pw_box.first.press("Enter")
        self._submits += 1
        say("  已自动填入 NUS 账号并提交。")

    def settle(self, limit: float) -> str:
        """Wait until redirects stop: URL unchanged for 3 s and document loaded."""
        last, since, t0 = None, time.time(), time.time()
        while time.time() - t0 < limit:
            self.auto_auth()
            url = self.page.url
            if url != last:
                last, since = url, time.time()
            else:
                try:
                    ready = self.page.evaluate("document.readyState") == "complete"
                except PWError:
                    ready = False
                if ready and time.time() - since >= 3:
                    break
            time.sleep(0.5)
        return self.page.url

    def title(self) -> str:
        try:
            return self.page.title()
        except PWError:
            return ""

    def bot_check(self) -> bool:
        t, u = self.title().lower(), self.page.url.lower()
        if any(b in t for b in BOT_TITLES) or any(b in u for b in BOT_URLS):
            return True
        try:
            return bool(self.page.query_selector("iframe[src*='challenges.cloudflare.com'], #challenge-form"))
        except PWError:
            return False

    def wait_login(self, timeout: float) -> bool:
        if load_creds():
            say(f"  正在自动登录 NUS（需要 MFA 时请在手机上确认，最多等 {int(timeout)} 秒）。")
        else:
            say(f"  需要 NUS 登录：请在打开的 Chrome 窗口里完成登录和 MFA（最多等 {int(timeout)} 秒）。")
        t0 = time.time()
        while time.time() - t0 < timeout:
            self.auto_auth()
            if is_proxied(self.page.url):
                self.settle(15)
                self.save_cookies()
                return True
            time.sleep(1.5)
        return False


# ---------------------------------------------------------------- PDF candidates
JS_LINKS = r"""
() => {
  const out = [];
  const push = (u, w, why) => { if (u) out.push([u, w, why]); };
  for (const m of document.querySelectorAll("meta[name='citation_pdf_url'], meta[name='wkhealth_pdf_url'], meta[property='citation_pdf_url']"))
    push(m.content, 100, "meta");
  for (const l of document.querySelectorAll("link[type='application/pdf']")) push(l.href, 80, "link");
  for (const a of document.querySelectorAll("a[href]")) {
    const h = a.href, t = (a.innerText || a.title || a.getAttribute('aria-label') || "").trim().toLowerCase();
    if (!/pdf|pdfft|pdfdirect|epdf|articlepdf|download/i.test(h + " " + t)) continue;
    let w = 0;
    if (/\.pdf(\?|$)|\/pdf\/|pdfft|pdfdirect|articlepdf/i.test(h)) w += 30;
    if (/download pdf|view pdf|full text pdf|^pdf$|pdf \(|article pdf/.test(t)) w += 30;
    if (/supplement|\bsi\b|esi|figure|reference|citation|ris|bib/i.test(h + " " + t)) w -= 60;
    if (w > 0) push(h, w, "anchor");
  }
  return out;
}
"""


def publisher_patterns(page_url: str, doi: str) -> list[str]:
    host = original_host(page_url)
    p = urlparse(page_url)
    base = f"{p.scheme}://{p.netloc}"
    c = []
    if host.endswith("pubs.acs.org") or host.endswith("science.org") or host.endswith("tandfonline.com") \
            or host.endswith("pnas.org") or host.endswith("journals.sagepub.com"):
        c += [f"{base}/doi/pdf/{doi}?download=true", f"{base}/doi/pdf/{doi}"]
    if "wiley.com" in host:
        c += [f"{base}/doi/pdfdirect/{doi}?download=true", f"{base}/doi/pdf/{doi}"]
    if host.endswith("link.springer.com"):
        c += [f"{base}/content/pdf/{doi}.pdf"]
    if host.endswith("nature.com") and "/articles/" in p.path:
        c += [f"{base}{p.path.rstrip('/')}.pdf"]
    if host.endswith("sciencedirect.com"):
        m = re.search(r"/pii/([A-Z0-9]+)", p.path, re.I)
        if m:
            c += [f"{base}/science/article/pii/{m.group(1)}/pdfft?isDTMRedir=true&download=true"]
    if host.endswith("pubs.rsc.org") and "articlelanding" in p.path:
        c += [base + p.path.replace("articlelanding", "articlepdf")]
    if host.endswith("iopscience.iop.org"):
        c += [f"{base}/article/{doi}/pdf"]
    if host.endswith("journals.aps.org") and "/abstract/" in p.path:
        c += [base + p.path.replace("/abstract/", "/pdf/")]
    return c


def candidates(br: Browser, doi: str) -> list[str]:
    try:
        raw = br.page.evaluate(JS_LINKS)
    except PWError:
        raw = []
    doi_l = doi.lower()
    own_pii = PII_RE.search(br.page.url)
    scored: dict[str, float] = {}
    for url, w, _why in raw:
        url = urljoin(br.page.url, url)
        ul = url.lower()
        other = DOI_RE.search(requests.utils.unquote(ul))
        if other and other.group(0).rstrip(".)]}") != doi_l and doi_l not in ul:
            continue  # link to a different paper (references, recommendations)
        pii = PII_RE.search(url)
        if pii and (not own_pii or pii.group(1).upper() != own_pii.group(1).upper()):
            continue  # Elsevier identifies references by PII, not DOI
        if doi_l in requests.utils.unquote(ul):
            w += 20
        scored[to_proxy(url)] = max(scored.get(to_proxy(url), -1e9), w)
    for i, url in enumerate(publisher_patterns(br.page.url, doi)):
        scored.setdefault(url, 90 - i)
    return [u for u, _ in sorted(scored.items(), key=lambda kv: -kv[1])][:8]


def is_pdf(b: bytes | None) -> bool:
    return bool(b) and b[:1024].lstrip().startswith(b"%PDF-")


def fetch_via_request(br: Browser, url: str, referer: str) -> bytes | None:
    try:
        r = br.ctx.request.get(url, headers={"Referer": referer, "Accept": "application/pdf,*/*;q=0.8"},
                               timeout=90000, max_redirects=10)
        body = r.body()
    except PWError:
        return None
    if is_pdf(body):
        return body
    # Some publishers answer with a small HTML page that points at the real file.
    if body and len(body) < 400_000:
        m = re.search(rb"https?://[^\"'\s<>]+?(?:\.pdf|pdf\.sciencedirectassets\.com/[^\"'\s<>]+)[^\"'\s<>]*", body)
        if m:
            nxt = m.group(0).decode("utf-8", "ignore").replace("&amp;", "&")
            try:
                r2 = br.ctx.request.get(nxt, headers={"Referer": url}, timeout=90000, max_redirects=10)
                b2 = r2.body()
                if is_pdf(b2):
                    return b2
            except PWError:
                pass
    return None


def fetch_via_page(br: Browser, url: str, wait: float = 25) -> bytes | None:
    page = br.ctx.new_page()
    resps, dls = [], []
    page.on("response", lambda r: resps.append(r))
    page.on("download", lambda d: dls.append(d))
    try:
        try:
            page.goto(url, wait_until="load", timeout=60000)
        except PWError:
            pass
        t0 = time.time()
        while time.time() - t0 < wait:
            if dls:
                try:
                    b = Path(dls[0].path()).read_bytes()
                    if is_pdf(b):
                        return b
                except PWError:
                    pass
            for r in list(resps):
                ct = (r.headers.get("content-type") or "").lower()
                if "pdf" in ct or r.url.lower().split("?")[0].endswith(".pdf"):
                    try:
                        b = r.body()
                        if is_pdf(b):
                            return b
                    except PWError:
                        pass
                    resps.remove(r)
            page.wait_for_timeout(1000)
    finally:
        try:
            page.close()
        except PWError:
            pass
    return None


def openalex_pdf_urls(doi: str) -> list[str]:
    try:
        r = requests.get(f"https://api.openalex.org/works/https://doi.org/{doi}", headers={"User-Agent": UA}, timeout=20)
        if not r.ok:
            return []
        w = r.json()
    except Exception:
        return []
    urls = []
    for loc in [w.get("best_oa_location") or {}] + (w.get("locations") or []):
        u = (loc or {}).get("pdf_url")
        if u and u not in urls:
            urls.append(u)
    return urls


def fetch_oa(doi: str, br: "Browser | None") -> tuple[bytes | None, str]:
    for u in openalex_pdf_urls(doi):
        if br:  # a real browser gets past the CDN filters that reject plain HTTP clients
            data = fetch_via_request(br, u, u) or fetch_via_page(br, u)
            if data:
                return data, u
            continue
        try:
            r = requests.get(u, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/pdf,*/*"},
                             timeout=60, allow_redirects=True)
            if r.ok and is_pdf(r.content):
                return r.content, u
        except Exception:
            continue
    return None, ""


# ---------------------------------------------------------------- manifest
FIELDS = ["time", "doi", "status", "route", "file", "pages", "doi_in_pdf", "title_overlap", "sha256",
          "landing_url", "title", "note"]


def load_done(out: Path) -> dict[str, str]:
    m = out / "manifest.csv"
    done = {}
    if m.exists():
        with m.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                if row.get("status") == "ok" and row.get("file") and (out / row["file"]).exists():
                    done[row["doi"]] = row["file"]
    return done


def write_row(out: Path, row: dict) -> None:
    m = out / "manifest.csv"
    new = not m.exists()
    with m.open("a", encoding="utf-8-sig" if new else "utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow(row)


# ---------------------------------------------------------------- commands
def cmd_setup(a) -> int:
    import keyring
    say("NUS 账号只保存在本机 Windows 凭据管理器（条目名 nus-fetch），程序登录时读取，不写进任何文件。")
    uid = input("NUS-ID（例如 e0123456）: ").strip()
    if not uid:
        say("未输入，未保存。")
        return 1
    pwd = getpass.getpass("密码（输入时不显示）: ")
    if not pwd or pwd != getpass.getpass("再输一次: "):
        say("两次不一致或为空，未保存。")
        return 1
    old = keyring.get_password(KEYRING_SERVICE, KEYRING_ID_SLOT)
    if old and old != uid:
        try:
            keyring.delete_password(KEYRING_SERVICE, old)
        except Exception:
            pass
    keyring.set_password(KEYRING_SERVICE, KEYRING_ID_SLOT, uid)
    keyring.set_password(KEYRING_SERVICE, uid, pwd)
    say("已保存。之后登录会自动填写。")
    return 0


def cmd_forget(a) -> int:
    import keyring
    if not a.yes:
        say("删除保存的账号密码需要显式加 --yes。未做任何改动。")
        return 1
    uid = keyring.get_password(KEYRING_SERVICE, KEYRING_ID_SLOT)
    for slot in [s for s in (uid, KEYRING_ID_SLOT) if s]:
        try:
            keyring.delete_password(KEYRING_SERVICE, slot)
        except Exception:
            pass
    say("已删除保存的 NUS 账号密码。")
    return 0


def cmd_login(a) -> int:
    br = Browser(headless=False)
    try:
        url = br.goto(LOGIN_PROBE, settle=20)
        if is_proxied(url):
            br.save_cookies()
            say("已登录：EZproxy 会话有效。")
            return 0
        if br.wait_login(a.timeout):
            say("登录成功，会话已保存。")
            return 0
        say("超时仍未登录。")
        return 1
    finally:
        br.close()


def cmd_status(a) -> int:
    br = Browser(headless=True)
    try:
        url = br.goto(LOGIN_PROBE, settle=20)
        ok = is_proxied(url)
        say("已登录：EZproxy 会话有效。" if ok else f"未登录（停在 {host_of(url)}）。运行 nus-fetch login。")
        return 0 if ok else 1
    finally:
        br.close()


def read_targets(a) -> list[str]:
    items = list(a.dois)
    if a.file:
        items += DOI_RE.findall(Path(a.file).read_text(encoding="utf-8", errors="ignore"))
    seen, out = set(), []
    for s in items:
        d = norm_doi(s)
        if d and d not in seen:
            seen.add(d)
            out.append(d)
    return out


def cmd_fetch(a) -> int:
    dois = read_targets(a)
    if not dois:
        sys.exit("没有找到 DOI。")
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    done = load_done(out)
    routes = [r.strip() for r in a.route.split(",") if r.strip()]
    br = None if a.no_browser else Browser(headless=a.headless)
    nus_ok = True
    stats = {"ok": 0, "skip": 0, "manual": 0, "fail": 0}
    run_rows: list[dict] = []
    try:
        for i, doi in enumerate(dois, 1):
            if doi in done and not a.force:
                say(f"[{i}/{len(dois)}] {doi}  已有 → {done[doi]}")
                stats["skip"] += 1
                run_rows.append({"doi": doi, "status": "skip", "file": done[doi]})
                continue
            meta = crossref(doi)
            say(f"[{i}/{len(dois)}] {doi}  {meta['title'][:70]}")
            row = {"time": datetime.now().isoformat(timespec="seconds"), "doi": doi, "title": meta["title"],
                   "status": "fail", "route": "", "note": ""}
            data, notes = None, []

            if br and nus_ok and "nus" in routes:
                landing = br.goto(f"{PROXY}/login?url=https://doi.org/{doi}")
                if is_auth(landing):
                    if not br.wait_login(min(a.wait_login, 90) if a.headless else a.wait_login):
                        nus_ok = False
                        notes.append("未登录 NUS，跳过机构通道")
                    else:
                        landing = br.goto(f"{PROXY}/login?url=https://doi.org/{doi}")
                if nus_ok:
                    row["landing_url"] = landing
                    # ScienceDirect answers every automated PDF request with its cra_js_challenge page,
                    # so its articles go straight to the manual list instead of being retried.
                    manual = br.bot_check() or original_host(landing).endswith("sciencedirect.com")
                    if not manual:
                        for c in candidates(br, doi):
                            got = fetch_via_request(br, c, landing) or fetch_via_page(br, c)
                            if got and wrong_paper(got, doi, meta["title"]):
                                notes.append(f"跳过一个不是本文的 PDF（{original_host(c)}）")
                                continue
                            if got:
                                data, row["route"] = got, "nus:" + original_host(c)
                                break
                    if not data and (doi.startswith("10.1016/") or original_host(landing).endswith("sciencedirect.com")):
                        got = fetch_elsevier_api(br, doi)
                        if got and not wrong_paper(got, doi, meta["title"]):
                            data, row["route"], manual = got, "nus:elsevier-api", False
                        elif (xml := fetch_elsevier_xml(br, doi)):
                            path = out / (file_name(meta, doi)[:-4] + ".xml")
                            path.write_bytes(xml)
                            path.with_suffix(".txt").write_text(xml_text(xml), encoding="utf-8")
                            row.update(status="ok", route="nus:elsevier-api-xml", file=path.name,
                                       sha256=hashlib.sha256(xml).hexdigest())
                            notes.append("API 只给全文 XML，已存 .xml 与纯文本 .txt")
                            manual = False
                    if row["status"] == "ok":
                        pass
                    elif manual and not data:
                        row["status"] = "manual"
                        if ELS_STATE["reason"] and (doi.startswith("10.1016/") or original_host(landing).endswith("sciencedirect.com")):
                            notes.append(ELS_STATE["reason"])
                            ELS_STATE["reason"] = ""
                        notes.append("出版商对自动化浏览器做人机验证；用 manual 命令在你的浏览器里打开，下载后用 collect 归档")
                    elif not data:
                        notes.append("机构通道未拿到 PDF（无订阅或页面结构未识别）")

            if not data and row["status"] != "ok" and "oa" in routes:
                data, src = fetch_oa(doi, br)
                if data:
                    row["route"] = "oa:" + host_of(src)

            if data:
                save_pdf(out, meta, doi, data, row, notes)
                stats["ok"] += 1
                say(f"    ✓ {row['route']}  {row['pages']} 页  → {row['file']}")
            elif row["status"] == "ok":
                stats["ok"] += 1
                say(f"    ✓ {row['route']}  → {row['file']}")
            elif row["status"] == "manual":
                stats["manual"] += 1
                say("    → 需手动下载（出版商人机验证）")
            else:
                stats["fail"] += 1
                say(f"    ✗ {'；'.join(notes) or '未找到 PDF'}")
            row["note"] = "；".join(notes)
            write_row(out, row)
            run_rows.append({k: row.get(k, "") for k in ("doi", "status", "route", "file", "pages", "doi_in_pdf",
                                                         "title", "landing_url", "note")})
    finally:
        if br:
            br.close()
    summary = {"out": str(out), "stats": stats, "rows": run_rows}
    (out / "last_run.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    if getattr(a, "json", False):
        print(json.dumps(summary, ensure_ascii=False))
    say(f"\n完成：成功 {stats['ok']}，已有 {stats['skip']}，需手动 {stats['manual']}，失败 {stats['fail']}。"
        f"清单：{out / 'manifest.csv'}")
    if stats["manual"]:
        say("需手动的文章：运行 manual 在你的浏览器里打开，点 PDF 下载后运行 collect 自动归档。")
    return 0 if stats["fail"] == 0 and stats["manual"] == 0 else 2


def save_pdf(out: Path, meta: dict, doi: str, data: bytes, row: dict, notes: list[str],
             doi_found: bool = False) -> Path:
    name = file_name(meta, doi)
    path = out / name
    if path.exists() and path.read_bytes() != data:
        path = out / (name[:-4] + "_" + re.sub(r"[^\w.-]", "_", doi)[-30:] + ".pdf")
    path.write_bytes(data)
    chk = check_pdf(data, doi, meta["title"])
    chk["doi_in_pdf"] = chk["doi_in_pdf"] or doi_found
    row.update(status="ok", file=path.name, sha256=hashlib.sha256(data).hexdigest(), **chk)
    if not chk["doi_in_pdf"] and chk["title_overlap"] < 0.5:
        notes.append("PDF 前两页未见该 DOI 且标题匹配低，请核对")
    return path


def pending_manual(out: Path) -> dict[str, dict]:
    """Latest manifest row per DOI whose status is manual (no later ok)."""
    m = out / "manifest.csv"
    last: dict[str, dict] = {}
    if m.exists():
        with m.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                last[row["doi"]] = row
    return {d: r for d, r in last.items() if r.get("status") == "manual"}


def cmd_manual(a) -> int:
    out = Path(a.out).resolve()
    todo = pending_manual(out)
    if not todo:
        say("没有待手动下载的文章。")
        return 0
    import webbrowser
    for doi, r in todo.items():
        url = f"{PROXY}/login?url=https://doi.org/{doi}"
        say(f"  {doi}  {r.get('title', '')[:70]}\n    {url}")
        if not a.list:
            webbrowser.open(url)
            time.sleep(0.8)
    say(f"共 {len(todo)} 篇。在浏览器里点「View PDF / Download」保存后，运行 collect 把它们归档到 {out}。")
    return 0


def collect_pass(out: Path, todo: dict[str, dict], pdfs: list[Path], move: bool) -> int:
    """File the given downloaded PDFs under their pending DOIs (claimed DOIs are removed from todo)."""
    files, seen = [], set()
    for p in sorted(pdfs, key=lambda q: -q.stat().st_mtime):
        try:
            data = p.read_bytes()
        except (OSError, MemoryError):
            say(f'  · {p.name}：读不了（文件占用或内存不足），跳过')
            continue
        if not is_pdf(data):
            continue
        sha = hashlib.sha256(data).hexdigest()
        if sha in seen:
            say(f"  · {p.name}：与更新的一个文件内容相同，跳过")
            continue
        seen.add(sha)
        pages = pdf_pages(data)
        m = ELS_FILE_RE.match(p.name)
        files.append({"path": p, "data": data, "pages": pages, "doi": printed_doi(pages, todo),
                      "pii": m.group(1).upper() if m else None})
    basis_text = {"doi": "PDF 内 DOI", "pii": "文件名 PII", "title": "标题词重合"}
    n = 0
    for f, doi, basis, score in match_collect(files, todo):
        r = todo.pop(doi)
        meta = crossref(doi)
        row = {"time": datetime.now().isoformat(timespec="seconds"), "doi": doi, "title": meta["title"],
               "route": "manual:" + original_host(r.get("landing_url", "")), "landing_url": r.get("landing_url", "")}
        notes: list[str] = []
        path = save_pdf(out, meta, doi, f["data"], row, notes, doi_found=basis == "doi")
        how = basis_text[basis] + (f" {score:.2f}" if basis == "title" else "")
        row["note"] = "；".join(notes + [f"按{how}认领，来自 {f['path'].name}"])
        write_row(out, row)
        if move:
            f["path"].unlink()
        say(f"  ✓ {doi}  ← {f['path'].name}  → {path.name}  （{how}）")
        n += 1
    return n


def cmd_collect(a) -> int:
    out = Path(a.out).resolve()
    todo = pending_manual(out)
    if not todo:
        say("没有待归档的文章。")
        return 0
    src = Path(a.src).expanduser()
    since = time.time() - a.hours * 3600
    pdfs = [p for p in src.glob("*.pdf") if p.stat().st_mtime >= since]
    # snapshot BEFORE the first pass: a download that completes while the (slow) first pass runs is new
    known = {}
    for p in src.glob("*.pdf"):
        try:
            known[p] = p.stat().st_mtime
        except OSError:
            pass
    say(f"在 {src} 里检查最近 {a.hours:g} 小时的 {len(pdfs)} 个 PDF，对 {len(todo)} 篇待归档文章。")
    n = collect_pass(out, todo, pdfs, a.move)
    if a.watch and todo:
        # Keep watching the download folder: every PDF that appears is filed at once, no key press needed.
        # Browsers write *.crdownload / *.partial first and rename to .pdf when complete.
        say(f"继续监视 {src}：在浏览器里下载剩下的 {len(todo)} 篇，保存后自动归档（Ctrl+C 结束，最多 {int(a.watch_minutes)} 分钟）。")
        for doi, r in todo.items():
            say(f"    待下载  {doi}  {r.get('title', '')[:70]}")
        t0 = time.time()
        try:
            while todo and time.time() - t0 < a.watch_minutes * 60:
                time.sleep(2)
                new = []
                for p in src.glob("*.pdf"):
                    try:
                        mt = p.stat().st_mtime
                    except OSError:
                        continue
                    if known.get(p) != mt:
                        known[p] = mt
                        new.append(p)
                if new:
                    time.sleep(1)          # let the browser finish closing the file
                    k = collect_pass(out, todo, new, a.move)
                    n += k
                    if k:
                        say(f"  还剩 {len(todo)} 篇。")
        except KeyboardInterrupt:
            say("已停止监视。")
    say(f"归档 {n} 篇，仍待手动 {len(todo)} 篇。")
    return 0


# ---------------------------------------------------------------- assisted download
def wait_for_user_check(br: Browser, timeout: float, label: str) -> bool:
    """A publisher bot check is open in the tool's window: the user completes it, the program only waits.
    Nothing on the check page is clicked, typed or solved by the program."""
    if not br.bot_check():
        return True
    try:
        br.page.bring_to_front()
    except PWError:
        pass
    say(f"    {label}：请在弹出的 Chrome 窗口里完成人机验证，通过后自动继续（最多等 {int(timeout)} 秒）。")
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(1)
        if not br.bot_check():
            br.settle(20)
            if not br.bot_check():
                say("    已通过验证，自动继续。")
                return True
    say("    等待人机验证超时。")
    return False


def fetch_in_window(br: Browser, url: str, check_timeout: float, wait: float = 40) -> bytes | None:
    """Open a PDF link in the tool's own window and capture the PDF (viewer response or download).
    A bot check on the way waits for the user, then the capture continues."""
    resps, dls = [], []
    on_resp, on_dl = (lambda r: resps.append(r)), (lambda d: dls.append(d))
    br.page.on("response", on_resp)
    br.page.on("download", on_dl)
    try:
        try:
            br.page.goto(url, wait_until="domcontentloaded", timeout=60000)
        except PWError:
            pass
        t0 = time.time()
        while time.time() - t0 < wait:
            if br.bot_check():
                if not wait_for_user_check(br, check_timeout, "PDF 页面"):
                    return None
                t0 = time.time()
            for d in list(dls):
                try:
                    b = Path(d.path()).read_bytes()
                    if is_pdf(b):
                        return b
                except (PWError, OSError, TypeError):
                    pass
                dls.remove(d)
            for r in list(resps):
                ct = (r.headers.get("content-type") or "").lower()
                if "pdf" in ct or r.url.lower().split("?")[0].endswith(".pdf"):
                    try:
                        b = r.body()
                        if is_pdf(b):
                            return b
                    except PWError:
                        pass
                resps.remove(r)
            try:
                br.page.wait_for_timeout(1000)
            except PWError:
                time.sleep(1)
    finally:
        br.page.remove_listener("response", on_resp)
        br.page.remove_listener("download", on_dl)
    return None


def cmd_assist(a) -> int:
    """Download the pending manual articles with as little work for the user as possible.

    Elsevier (10.1016, ScienceDirect) blocks the PDF button in any automated window even after its bot check is
    passed, so those articles open in the user's own browser, and the program watches the download folder and
    files each PDF the moment it lands (no collect step). Other publishers open in the tool's Chrome window: where
    a bot check appears the user completes it, then the program finds the PDF, checks it is the right paper and
    files it (no save dialog). Whatever the window cannot fetch also goes to the user's browser."""
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    dois = read_targets(a) if (a.dois or a.file) else list(pending_manual(out))
    done = load_done(out)
    dois = [d for d in dois if d not in done]
    if not dois:
        say("没有待下载的文章。")
        return 0
    to_browser = [d for d in dois if d.startswith("10.1016/")]
    in_window = [d for d in dois if d not in to_browser]
    say(f"共 {len(dois)} 篇：{len(in_window)} 篇在本工具的 Chrome 窗口里自动下载，"
        f"{len(to_browser)} 篇 ScienceDirect 文章在你自己的浏览器里打开、下载后自动归档。")
    br = Browser(headless=False) if in_window else None
    try:
        for i, doi in enumerate(in_window, 1):
            meta = crossref(doi)
            say(f"[{i}/{len(in_window)}] {doi}  {meta['title'][:70]}")
            row = {"time": datetime.now().isoformat(timespec="seconds"), "doi": doi, "title": meta["title"],
                   "status": "manual", "route": "", "note": ""}
            notes: list[str] = []
            landing = br.goto(a.url_template.format(doi=doi))
            if is_auth(landing):
                if not br.wait_login(a.wait_login):
                    say("    未登录 NUS，剩下的改在你的浏览器里打开。")
                    to_browser += in_window[i - 1:]
                    break
                landing = br.goto(a.url_template.format(doi=doi))
            if original_host(landing).endswith("sciencedirect.com"):
                to_browser.append(doi)
                say("    ScienceDirect 文章，改在你的浏览器里打开")
                continue
            if br.bot_check():
                if not wait_for_user_check(br, a.check_timeout, "文章页"):
                    to_browser.append(doi)
                    continue
                landing = br.page.url
            row["landing_url"] = landing
            data = None
            for c in candidates(br, doi):
                got = fetch_in_window(br, c, a.check_timeout) or fetch_via_request(br, c, landing)
                if got and wrong_paper(got, doi, meta["title"]):
                    notes.append(f"跳过一个不是本文的 PDF（{original_host(c)}）")
                    got = None
                if got:
                    data, row["route"] = got, "assist:" + original_host(c)
                    break
                # the PDF attempt may have left the window elsewhere; return to the article for the next link
                if br.page.url != landing:
                    br.goto(landing)
                    if br.bot_check() and not wait_for_user_check(br, a.check_timeout, "文章页"):
                        break
            if data:
                path = save_pdf(out, meta, doi, data, row, notes)
                row["note"] = "；".join(notes)
                write_row(out, row)
                say(f"    ✓ {row['route']}  {row['pages']} 页  → {path.name}")
            else:
                to_browser.append(doi)
                say("    ✗ 窗口里没取到 PDF，改在你的浏览器里打开")
    finally:
        if br:
            br.close()
    if not to_browser:
        say("\n完成：全部自动归档。")
        return 0
    # hand the rest to the user's own browser and file the downloads as they land
    pending = pending_manual(out)
    import webbrowser
    say(f"\n在你的浏览器里打开 {len(to_browser)} 篇：每篇点 View PDF / Download PDF（存到「下载」即可）。")
    for doi in to_browser:
        if doi not in pending:
            write_row(out, {"time": datetime.now().isoformat(timespec="seconds"), "doi": doi, "status": "manual",
                            "title": crossref(doi)["title"], "note": "assist 交给用户浏览器"})
        webbrowser.open(f"{PROXY}/login?url=https://doi.org/{doi}")
        time.sleep(0.8)
    return cmd_collect(argparse.Namespace(out=str(out), src=a.src, hours=a.hours, move=True, watch=True,
                                          watch_minutes=a.watch_minutes))


ELS_FILE_RE = re.compile(r"1-s2\.0-([A-Z0-9]{10,20})-main\b", re.I)


def match_collect(files: list[dict], todo: dict[str, dict]) -> list[tuple[dict, str, str, float]]:
    """Pair downloaded PDFs with pending DOIs; returns (file, doi, basis, score) for each filed pair.

    files are newest first, each {"path", "pages", "doi" (printed_doi), "pii" (from 1-s2.0-<PII>-main.pdf)}.
    1. A printed DOI decides: the file goes to that pending DOI or, if it is not pending, nowhere.
    2. Without a printed DOI, an Elsevier file name PII goes to the pending row whose landing_url has that PII.
    3. Only files with neither go to title overlap (>= 0.8), best pair across all files and DOIs first; a file
       carrying a PII is never paired with a row whose own PII is known (it differs). Ties are left unfiled."""
    out: list[tuple[dict, str, str, float]] = []
    claimed: dict[str, str] = {}
    row_pii = {}
    for d, r in todo.items():
        m = PII_RE.search(r.get("landing_url") or "")
        if m:
            row_pii[d] = m.group(1).upper()
    pii_row = {v: k for k, v in row_pii.items()}

    def claim(f: dict, d: str, basis: str, score: float = 1.0) -> None:
        if d in claimed:
            say(f"  · {f['path'].name}：{d} 已由 {claimed[d]} 认领（{basis}），跳过")
            return
        claimed[d] = f["path"].name
        out.append((f, d, basis, score))

    rest = []
    for f in files:
        if f["doi"]:
            if f["doi"] in todo:
                if f["pii"] and row_pii.get(f["doi"], f["pii"]) != f["pii"]:
                    say(f"  · {f['path'].name}：文件名 PII 与 {f['doi']} 的落地页不符，按 PDF 内 DOI 认领")
                claim(f, f["doi"], "doi")
            else:
                say(f"  · {f['path'].name}：PDF 印的 DOI 是 {f['doi']}，不在待归档清单，跳过")
        elif f["pii"] and f["pii"] in pii_row:
            claim(f, pii_row[f["pii"]], "pii")
        else:
            rest.append(f)

    pairs = []
    for f in rest:
        text = " ".join(f["pages"][:2])
        for d, r in todo.items():
            if d in claimed or (f["pii"] and d in row_pii):
                continue
            s = title_overlap(text, r.get("title", ""))
            if s >= 0.8:
                pairs.append((s, f, d))
    used_files: set[int] = set()
    while pairs:
        top = max(s for s, _, _ in pairs)
        tied = [(f, d) for s, f, d in pairs if s == top]
        nf = {id(f): sum(id(g) == id(f) for g, _ in tied) for f, _ in tied}
        nd = {d: sum(e == d for _, e in tied) for _, d in tied}
        for f, d in tied:
            if nf[id(f)] == 1 and nd[d] == 1:
                claim(f, d, "title", top)
            else:
                say(f"  · {f['path'].name}：与 {d} 的标题匹配 {top:.2f} 不唯一，未认领")
                claimed.setdefault(d, "")
            used_files.add(id(f))
        pairs = [(s, f, d) for s, f, d in pairs if id(f) not in used_files and d not in claimed]
    return out


def elsevier_key() -> str | None:
    try:
        import keyring
        return keyring.get_password(KEYRING_SERVICE, KEYRING_ELSEVIER_SLOT)
    except Exception:
        return None


ELS_API = "https://api.elsevier.com/content/article/doi/"
ELS_STATE = {"reason": ""}


def _els_get(doi: str, query: str, accept: str) -> bytes | None:
    """Elsevier's Article Retrieval API, called directly.
    Entitlement is decided by the caller's IP, so it only delivers full text on the NUS network or NUS VPN.
    EZproxy does not forward the X-ELS-APIKey header, and the key is never put into a URL."""
    key = elsevier_key()
    if not key:
        ELS_STATE["reason"] = "未保存 Elsevier API key"
        return None
    try:
        r = requests.get(ELS_API + doi + query, headers={"X-ELS-APIKey": key, "Accept": accept}, timeout=90)
    except Exception as e:
        ELS_STATE["reason"] = f"Elsevier API 连接失败：{type(e).__name__}"
        return None
    status = r.headers.get("X-ELS-Status", "")
    if r.status_code == 403 and "insufficient" in status.lower():
        ELS_STATE["reason"] = "Elsevier API：当前网络无订阅权限，连 NUS VPN 或在校园网下重跑即可"
    elif r.status_code == 429:
        ELS_STATE["reason"] = "Elsevier API 限流，稍后重跑"
    elif r.status_code != 200:
        ELS_STATE["reason"] = f"Elsevier API 返回 {r.status_code} {status[:80]}"
    return r.content if r.status_code == 200 else None


def fetch_elsevier_api(br: "Browser | None", doi: str) -> bytes | None:
    body = _els_get(doi, "?httpAccept=application/pdf", "application/pdf")
    # Without entitlement the API can still answer with a one-page preview.
    if body and is_pdf(body) and check_pdf(body, doi, "")["pages"] > 1:
        return body
    return None


def fetch_elsevier_xml(br: "Browser | None", doi: str) -> bytes | None:
    """Full-text XML from the same API, for entitlements that do not include the PDF rendition."""
    body = _els_get(doi, "?view=FULL", "text/xml")
    return body if body and body.count(b"<ce:para") >= 5 else None



def xml_text(xml: bytes) -> str:
    t = xml.decode("utf-8", "ignore")
    t = re.sub(r"<(ce:section-title|ce:title|ce:para|ce:simple-para|ce:caption)\b[^>]*>", "\n\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]+", " ", t)).strip()


def cmd_setup_elsevier(a) -> int:
    import keyring
    say("Elsevier API key 在 https://dev.elsevier.com 用你的 Elsevier 账号免费申请；只存进 Windows 凭据管理器。")
    key = getpass.getpass("API key（输入时不显示）: ").strip()
    if not key:
        say("未输入，未保存。")
        return 1
    keyring.set_password(KEYRING_SERVICE, KEYRING_ELSEVIER_SLOT, key)
    say("已保存。ScienceDirect 文章会先走 Elsevier API。")
    return 0


def wrong_paper(data: bytes, doi: str, title: str) -> bool:
    chk = check_pdf(data, doi, title)
    return bool(title) and not chk["doi_in_pdf"] and chk["title_overlap"] < 0.5


def cmd_search(a) -> int:
    params = {"search": a.query, "per-page": a.n, "sort": "relevance_score:desc",
              "select": "doi,title,publication_year,cited_by_count,primary_location,open_access"}
    flt = []
    if a.from_year:
        flt.append(f"from_publication_date:{a.from_year}-01-01")
    if a.type:
        flt.append(f"type:{a.type}")
    if flt:
        params["filter"] = ",".join(flt)
    r = requests.get("https://api.openalex.org/works", params=params, headers={"User-Agent": UA}, timeout=30)
    r.raise_for_status()
    rows = r.json().get("results", [])
    dois = []
    for k, w in enumerate(rows, 1):
        doi = (w.get("doi") or "").replace("https://doi.org/", "")
        src = (((w.get("primary_location") or {}).get("source")) or {}).get("display_name") or ""
        oa = "OA" if (w.get("open_access") or {}).get("is_oa") else "  "
        say(f"{k:>2}. {w.get('publication_year')}  cit {w.get('cited_by_count'):>5}  {oa}  {doi:<40}  "
            f"{(w.get('title') or '')[:90]}  [{src[:40]}]")
        if doi:
            dois.append(doi)
    if a.save:
        Path(a.save).write_text("\n".join(dois) + "\n", encoding="utf-8")
        say(f"DOI 已写入 {a.save}")
    a._dois = dois
    return 0


def cmd_find(a) -> int:
    a.save = None
    cmd_search(a)
    if not a._dois:
        say("没有检索到带 DOI 的结果。")
        return 1
    a.dois, a.file = a._dois, None
    return cmd_fetch(a)


def add_fetch_opts(p) -> None:
    p.add_argument("-o", "--out", default=".", help="output folder (manifest.csv is written there)")
    p.add_argument("--route", default="nus,oa", help="order of routes: nus,oa | nus | oa")
    p.add_argument("--headless", action="store_true", help="no window; MFA push still works, 90 s limit")
    p.add_argument("--wait-login", type=float, default=300, help="seconds to wait for re-login mid-run")
    p.add_argument("--force", action="store_true", help="re-download DOIs already in manifest.csv")
    p.add_argument("--no-browser", action="store_true", help="OA route with plain HTTP only (many publishers refuse it)")
    p.add_argument("--json", action="store_true", help="also print the run summary as one JSON line")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="nus-fetch", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("setup").set_defaults(fn=cmd_setup)
    p = sub.add_parser("forget")
    p.add_argument("--yes", action="store_true", help="really delete the saved NUS-ID and password")
    p.set_defaults(fn=cmd_forget)
    sub.add_parser("setup-elsevier", help="save an Elsevier API key (dev.elsevier.com)").set_defaults(fn=cmd_setup_elsevier)
    p = sub.add_parser("login")
    p.add_argument("--timeout", type=float, default=600)
    p.set_defaults(fn=cmd_login)
    p = sub.add_parser("status")
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser("fetch")
    p.add_argument("dois", nargs="*")
    p.add_argument("-f", "--file", help="text/CSV/BibTeX file; every DOI in it is fetched")
    add_fetch_opts(p)
    p.set_defaults(fn=cmd_fetch)
    p = sub.add_parser("find", help="search OpenAlex and download the hits in one go")
    p.add_argument("query")
    p.add_argument("-n", type=int, default=10)
    p.add_argument("--from-year", type=int)
    p.add_argument("--type")
    add_fetch_opts(p)
    p.set_defaults(fn=cmd_find)
    p = sub.add_parser("manual", help="open the articles that need a manual download in your browser")
    p.add_argument("-o", "--out", default=".")
    p.add_argument("--list", action="store_true", help="only print the links")
    p.set_defaults(fn=cmd_manual)
    p = sub.add_parser("collect", help="file manually downloaded PDFs under their DOI")
    p.add_argument("-o", "--out", default=".")
    p.add_argument("--src", default=str(Path(os.environ.get("USERPROFILE", "~")) / "Downloads"))
    p.add_argument("--hours", type=float, default=48)
    p.add_argument("--move", action="store_true", help="delete the copy in --src after filing")
    p.add_argument("--watch", action="store_true", help="keep watching --src and file each new PDF as it appears")
    p.add_argument("--watch-minutes", type=float, default=60)
    p.set_defaults(fn=cmd_collect)
    p = sub.add_parser("assist", help="download the manual articles in the tool's window; you only pass the bot check")
    p.add_argument("dois", nargs="*")
    p.add_argument("-f", "--file", help="text/CSV/BibTeX file (default: the pending manual articles in --out)")
    p.add_argument("-o", "--out", default=".")
    p.add_argument("--check-timeout", type=float, default=600, help="seconds to wait for you to pass a bot check")
    p.add_argument("--wait-login", type=float, default=300)
    p.add_argument("--url-template", default=PROXY + "/login?url=https://doi.org/{doi}", help=argparse.SUPPRESS)
    p.add_argument("--src", default=str(Path(os.environ.get("USERPROFILE", "~")) / "Downloads"),
                   help="download folder watched for the articles opened in your browser")
    p.add_argument("--hours", type=float, default=48)
    p.add_argument("--watch-minutes", type=float, default=60)
    p.set_defaults(fn=cmd_assist)
    p = sub.add_parser("search")
    p.add_argument("query")
    p.add_argument("-n", type=int, default=20)
    p.add_argument("--from-year", type=int)
    p.add_argument("--type", help="OpenAlex work type, e.g. article, review")
    p.add_argument("--save", help="write the DOIs to this file")
    p.set_defaults(fn=cmd_search)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
