# nus-fetch

经 NUS 图书馆官方 EZproxy（`libproxy1.nus.edu.sg`）登录后按 DOI 下载论文 PDF；拿不到时退到 OpenAlex 开放获取副本。
与 `C:\Users\ASUS\Documents\论文` 的 nus-library MCP 互不依赖：独立的 Chrome 资料夹、独立的会话。

## 日常用法

双击桌面「NUS论文下载器」（即 `D:\Tools\nus-fetch\NUS论文下载器.bat`），按菜单操作：

（bat 只是纯 ASCII 启动器，菜单在 `menu.ps1` 里：cmd.exe 读含中文的 UTF-8 批处理会错位，2026-10-06 起改成这样。）

1. 第一次先选 **1**，输入 NUS-ID（如 `e0123456`）和密码。它们保存在 Windows 凭据管理器（条目名 `nus-fetch`，按当前
   Windows 用户 DPAPI 加密），不写进任何文件，也不出现在输出和日志里。改密码后再选一次 1；选 **X** 并输入 YES 才会删除（命令行 `forget` 也必须带 `--yes`）。
2. 选 **2** 登录：图书馆身份页自动点 **NUS Current Student**，NUS ADFS（`vafs.u.nus.edu`）页面自动填账号密码并提交，
   你只需在手机上确认 MFA。会话保存在本工具的资料夹里；下载途中过期会自动重新登录。
3. 选 **4** 输 DOI，选 **5** 给文件，或把 txt / csv / bib 文件直接拖到 bat 图标上批量下载。
   默认存到 `D:\论文-AI4S\literature\pdf`。选 **6** 用 OpenAlex 检索（只列出，DOI 存进 `last_search_dois.txt`），选 **F** 检索后直接下载前 N 条。
4. Elsevier（ScienceDirect）对自动化浏览器一律弹人机验证，这类文章记为「需手动」。
   选 **7**（`assist`，推荐）：程序在自己的 Chrome 窗口里逐篇打开；出现人机验证时窗口会弹到前面，**你只需完成验证**，
   程序只等待、不碰验证页；通过后它自己找 PDF、核对 DOI，直接存进保存文件夹并写清单，不弹「另存为」、也不需要再归档。
   PDF 链接上再弹一次验证也一样处理。没取到的仍记为需手动。
   选 **8**：在你自己的浏览器里逐篇打开，程序同时监视「下载」文件夹，PDF 一落地就自动认领、改名、移进保存文件夹
   （Ctrl+C 结束，默认最多 60 分钟）。认领顺序：
   ① PDF 自己印的 DOI（逐页找，以第一个出现 DOI 的那页为准，参考文献不算）决定归属，DOI 不在待归档清单就不认领；
   ② 没印 DOI 时，Elsevier 文件名 `1-s2.0-<PII>-main.pdf` 的 PII 对清单里落地页的 PII；
   ③ 两样都没有才按标题词重合（≥ 0.8），全部文件×全部待归档 DOI 取得分最高的配对，并列不认领。
   人机验证一律由你完成，程序不做任何自动处理。
5. 选 **E** 保存 Elsevier API key（https://dev.elsevier.com 免费申请）。Elsevier 按请求来源 IP 判断机构订阅，
   所以这条通道只在 **NUS 校园网或 NUS VPN** 下生效：拿到 PDF 就存 PDF，只给全文时存 `.xml` 和纯文本 `.txt`。
   校外时清单 note 会写「当前网络无订阅权限」；连上 VPN 后对同一批 DOI 重跑 fetch 即可（manual 条目会重试）。
   实测（2026-10-05）：EZproxy 不转发 `X-ELS-APIKey` 头（经代理时 Elsevier 报 Invalid API Key），key 也不放进 URL，
   因此不经代理、直连 `api.elsevier.com`。

自动填写只在 `https://vafs.u.nus.edu/adfs/` 上进行，每次运行最多提交 2 次；页面一旦报登录错误立即停止，避免锁号。

## 命令行

```bash
D:\Tools\nus-fetch\nus-fetch.cmd fetch 10.1021/acscatal.xxxx -o D:\论文-AI4S\literature\pdf
```

| 命令 | 作用 |
|---|---|
| `setup` / `forget --yes` | 保存 / 删除 NUS 账号密码（Windows 凭据管理器） |
| `setup-elsevier` | 保存 Elsevier API key |
| `find "关键词" [-n 10] [-o 目录]` | OpenAlex 检索后直接下载前 N 条 |
| `login [--timeout 600]` | 打开 NUS 登录页，自动选 Current Student、自动填写，等 MFA 完成后保存会话 |
| `status` | 无窗口检查会话是否仍有效 |
| `assist [DOI ...] [-f 文件] [-o 目录] [--check-timeout 600]` | 在本工具窗口里下载需手动的文章：你过人机验证，其余自动（默认取 `-o` 清单里待手动的条目） |
| `manual [--list]` / `collect [--src 下载目录] [--hours 48] [--move] [--watch]` | 在你的浏览器打开需手动下载的文章 / 认领手动下载的 PDF（`--watch` 持续监视、落地即归档） |
| `fetch DOI ... [-f 文件] [-o 目录]` | 下载；`-f` 可给任意文本/CSV/BibTeX，里面所有 DOI 都会取 |
| `search "关键词" [-n 20] [--from-year 2015] [--save dois.txt]` | OpenAlex 检索，输出 DOI/年份/期刊/引用数 |

`fetch` 选项：`--route nus,oa`（默认，先机构后开放获取）、`--headless`（无窗口；需要 MFA 时最多等 90 秒）、
`--wait-login 300`（运行中重新登录的等待秒数）、`--force`（重下已有条目）、`--json`（结束时输出一行 JSON 汇总）。
每次运行都在输出目录写 `last_run.json`（每个 DOI 的 status ok / skip / manual / fail、文件、页数、校验）。

测试时设 `NUS_FETCH_KEYRING=nus-fetch-selftest`、`NUS_FETCH_HOME=<临时目录>`，不碰真实账号与浏览器资料夹。
`collect` 的回归测试：`.venv\Scripts\python.exe test_collect.py`（合成 PDF，全在临时目录里跑）。
`assist` 与 `collect --watch` 的端到端测试：`.venv\Scripts\python.exe test_assist.py`（本地假出版商，文章页和 PDF 链接各弹一次会自己通过的验证页；会弹出一个 Chrome 窗口几秒钟）。

## 每篇的处理顺序

1. `https://libproxy1.nus.edu.sg/login?url=https://doi.org/<DOI>`，等重定向停下；落到 NUS 登录页时自动登录（MFA 等你确认）。
2. 在出版商页面收集 PDF 候选：`citation_pdf_url` 元数据、PDF 链接（指向其他 DOI 的参考文献链接剔除），以及 ACS / Wiley / Science /
   Springer / Nature / ScienceDirect / RSC / IOP / APS / T&F / PNAS 的固定 PDF 路径。
3. 先用浏览器上下文的请求（共享登录 cookie）取，失败再开新标签页抓 PDF 响应或下载。
4. 出版商人机验证页（Cloudflare、ScienceDirect `cra_js_challenge`）不做任何处理，状态记为 `manual`，交给 `manual` / `collect`。
   取到的 PDF 若前两页既无该 DOI、标题词重合又低于 0.5，视为别的文章，丢弃并试下一个候选（Elsevier 参考文献按 PII 过滤）。
5. 机构通道没拿到时，用同一个浏览器取 OpenAlex 列出的开放获取 PDF。

## 实测（2026-10-05，机构通道）

ACS、Wiley（含 SICI 旧式 DOI）、Nature、Science、Springer（期刊与图书章节）、RSC、Taylor & Francis 9/9 成功，
标题全部匹配；ScienceDirect 归入手动。开放获取通道实测 MDPI、RSC 成功。

无窗口模式（`--headless`）实测 ACS、Nature 正常；Elsevier 无 key 时归入手动。

## 输出

`-o` 目录下：`作者_年份_标题.pdf` 与 `manifest.csv`（doi、status、route、file、pages、doi_in_pdf、title_overlap、sha256、
landing_url、note）。`manifest.csv` 里已成功且文件仍在的 DOI 下次自动跳过。`doi_in_pdf` 为假且标题词重合低于 0.5 时 note 提示核对。

## 文件

- `nus_fetch.py`：全部逻辑；`NUS论文下载器.bat`：中文菜单；`nus-fetch.cmd`：命令行入口。
- `.venv`：Python 3.12 + playwright + requests + pypdf + keyring，浏览器用本机 Chrome（`channel="chrome"`），不下载 Chromium。
- `profile/`、`state/cookies.json`：本工具的 Chrome 资料夹和 EZproxy 会话 cookie，只存在本机，已列入 `.gitignore`。
