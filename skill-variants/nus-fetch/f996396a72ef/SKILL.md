---
name: nus-fetch
description: Find and download journal papers through the user's NUS Libraries login (EZproxy) with the local nus-fetch tool — OpenAlex search, DOI lists, batch PDF download, manifest with DOI/title checks. Use whenever a task needs paper full texts or literature PDFs (找文献、下载论文、查文献、文献 PDF、批量下载 DOI、literature extraction, reading published catalysts data), instead of the older nus-library MCP.
---

# nus-fetch

Tool: `D:\Tools\nus-fetch` (README there). Interpreter: `D:\Tools\nus-fetch\.venv\Scripts\python.exe nus_fetch.py`.
Run it directly with Python, not through `nus-fetch.cmd`, when a DOI contains `<`, `>` or `;` (old Wiley SICI DOIs).

## NUS EZproxy routing

- **Everyday Chrome.** Open Zotero Connector → Options → Proxies. On this machine (verified 2026-12-02),
  `Enable proxy redirection` and `Automatically detect new proxies` are on. The saved NUS rule has automatic
  hostname association enabled. It sends matching sites to `https://login.libproxy1.nus.edu.sg/login?qurl=%u`
  and recognizes proxied article URLs matching `%h.libproxy1.nus.edu.sg/%p`. The current host list includes
  `www.sciencedirect.com`, `linkinghub.elsevier.com`, `www.nature.com`, `pubs.acs.org`, and `journals.aps.org`.
- **Restore browser routing if needed.** Enable those two Zotero settings, open a supported publisher through
  NUS Libraries or via `https://libproxy1.nus.edu.sg/login?url=<URL>`, sign in if prompted, and accept Zotero's
  prompt to remember the proxy. Check the saved rule's hostnames if a publisher link opens without EZproxy.
- **CLI and one-off links.** `fetch` sends each DOI explicitly to
  `https://libproxy1.nus.edu.sg/login?url=https://doi.org/<DOI>` using the tool's own Chrome profile
  (`D:\Tools\nus-fetch\profile`). To open a DOI or publisher URL manually through NUS, use the same `login?url=`
  entry. Percent-encode the complete target when it contains query parameters. A proxied ACS page, for example,
  uses the host `pubs-acs-org.libproxy1.nus.edu.sg`.
- **ScienceDirect on campus or NUS VPN.** The assist queue chooses a direct article link on the NUS network
  and an EZproxy link off it. It opens the default browser. If a direct-link test lands on `.libproxy1.nus.edu.sg`,
  check the Zotero rule for `www.sciencedirect.com` and `linkinghub.elsevier.com`.

## Agent workflow

1. Session check: `python nus_fetch.py status`. If it reports 未登录, run `python nus_fetch.py login`.
   Login is automatic (saved NUS-ID/password in Windows Credential Manager, Current Student auto-selected);
   tell the user to approve the MFA push on the phone. If it says the credentials are not saved, ask the user
   to run menu option 1 of the desktop shortcut「NUS论文下载器」. Never ask for, read, print or type the password.
2. Find candidates: `python nus_fetch.py search "query" -n 30 --from-year 2010 --save dois.txt`, or build a DOI
   list from WebSearch / Crossref / the paper's references.
3. Download: `python nus_fetch.py fetch -f dois.txt -o <project>\literature\pdf --headless --json`
   (or `find "query" -n 10 -o ... --headless --json` to do both). Read `<out>\last_run.json` or the JSON line:
   per DOI `status` ok / skip / manual / fail, `file`, `pages`, `doi_in_pdf`.
4. `status: manual` = the publisher shows a bot check (all ScienceDirect without an Elsevier API key).
   Do not automate it and never use computer use or any other means to pass a CAPTCHA / human-verification page.
   Tell the user to run menu 7 (opens them in their browser) and then menu 8 (collect files them by DOI).
   An Elsevier API key is saved (keyring). The API is called directly and only grants full text from an NUS IP:
   if notes say 当前网络无订阅权限, ask the user to connect NUS VPN and rerun the same fetch (manual rows retry).
   Never put the key in a URL or command; EZproxy drops the key header, so the proxied API host is not used.
5. Before relying on a file, check `doi_in_pdf` / note; a PDF that matches neither DOI nor title is already discarded.

## Safety rules for working on the tool itself

- Credentials live in keyring service `nus-fetch`. Tests must set `NUS_FETCH_KEYRING=nus-fetch-selftest`
  (and `NUS_FETCH_HOME=<scratch>` when the browser profile must not be touched). `forget` refuses without `--yes`.
- Before driving the bat menu in a test, confirm the bat on disk is the version you expect (a failed write once
  made an old menu run and deleted the user's saved login). Feed only non-destructive choices.
- Kill only processes you started, by PID.
