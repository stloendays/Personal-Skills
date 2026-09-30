# NUS Library MCP

一个本地 stdio MCP Server：用持久化 Playwright 浏览器打开 NUSearch+，由用户亲自完成 NUS
登录/MFA，然后让 MCP 搜索论文、打开全文入口并把 PDF 保存到 D 盘。

现在也包含一个不依赖 Codex 的本机网页 GUI。

## 最快使用：本机 GUI

双击：

```text
C:\Users\ASUS\Documents\论文\启动-NUS论文下载器.cmd
```

启动器会打开 `http://127.0.0.1:43127`。保持命令窗口开启；关闭窗口或按 `Ctrl+C` 即可
停止 GUI 服务。

在页面中依次点击：

1. **打开登录浏览器**，自行完成 NUS 密码和 MFA。
2. **检查状态**。
3. 已知 DOI 或文章链接时，可直接用 ACCESS 面板的**直接下载**框，跳过检索。该入口先
   直连出版商，拿不到 PDF 时自动改走 NUS EZproxy 重试一次。
4. 否则输入论文标题、DOI、作者或关键词并搜索。
5. 全选、按相似度阈值选择或逐篇勾选；默认按结果顺序逐篇处理（并发数为 1），也可手动
   设置 1–4 个任务。搜索可连续读取最多 5 页、缓存 50 条去重结果；未就绪的全文链接默认
   每 2 分钟自动复查。
6. GUI 在每次导航、弹窗和重定向后依次检查：NUS 电子资源身份页（选择 Current Student）、
   已由浏览器填好的 NUS ADFS 登录页（仅点击登录）、出版商 Staff/Student 分支、
   **Full Text Online**、PDF 按钮、内嵌阅读器及 PDF 网络响应。下载后会提取摘要、方法、
   结果和结论等筛查信息。
   顺序批量任务对每篇论文重新创建页面级状态，并在整个浏览器上下文监听新标签页的 PDF；
   若新标签页已经停在 `.pdf` 地址，会重载一次并从 Chromium 网络响应中校验、保存文件。
7. 若出版商仍要求密码、MFA 或验证码，在保留的受管浏览器页面中自行完成；任务会按设定
   间隔自动重新检查，无需重新点击下载。

GUI 只监听 `127.0.0.1`，验证 Host、Origin 和本地请求令牌，不向局域网开放。不要同时
运行 GUI 和 MCP：它们共用同一个持久化浏览器 profile，同时启动会产生 profile 锁。

## 出版商自动化模板

模板文件位于：

```text
D:\NUS-Library-MCP\publisher-templates.json
```

默认模板在页面同时明确出现 `Staff` 和 `Student` 时，优先点击 Student 分支；随后按
`Full Text Online`、`Download PDF`、`View PDF`、`Full Text PDF` 等模板文案继续查找
PDF。它不会填写、读取或保存密码；若 NUS 登录页的账号和密码输入框已经由浏览器或用户
填好，则只点击一次登录按钮。它不处理验证码或绕过访问控制。遇到新的出版商文案，可以在 JSON 中追加
`preferredLabels` 或 `pdfLinkLabels`，重启 GUI 后生效。

## 已提供的工具

| MCP 工具 | 用途 |
| --- | --- |
| `nus_start_login` | 打开可见浏览器；用户自行登录，不接收用户名、密码或 MFA |
| `nus_auth_status` | 检查 NUSearch+ 页面是否看起来已经登录 |
| `nus_search_papers` | 搜索论文，支持筛选、跨页抓取（最多 5 页）及最多 50 条去重结果 |
| `nus_batch_download` | 按显式勾选或相似度阈值启动顺序/受控并发下载与 PDF 筛查后台任务 |
| `nus_job_status` | 查询后台任务状态 |
| `nus_list_jobs` | 列出当前 MCP 进程中的后台任务 |
| `nus_proxy_status` | 确认图书馆代理是否已识别当前 NUS 账号；未识别时把登录页留在前台 |
| `nus_open_result` | 打开最近一次搜索中的指定结果 |
| `nus_download_paper` | 自动进入全文入口并尝试下载 PDF |
| `nus_download_reference` | 直接按 DOI 或文章链接下载，无需先经过 NUSearch+ 检索 |
| `nus_download_current_pdf` | 出版商页面需手动操作时，在用户打开 PDF 后保存当前 PDF |
| `nus_download_references` | 直接传一组 DOI/链接（最多 100 条，无需 CSV），后台逐条走 NUS 代理下载，立即返回任务 id |
| `nus_wait_job` | 等待后台任务：完成、失败或开始需要用户登录时立即返回，否则最长等 `timeout_sec` |
| `nus_analyze_pdf` | 对任意本地 PDF 或文件夹提取标题、DOI、关键词、摘要、方法、结果、结论 |
| `nus_list_downloads` | 列出下载文件夹（或指定文件夹）里的 PDF：完整路径、大小、是否已有分析 JSON |
| `nus_download_manifest` / `nus_manifest_status` | 按参考文献 CSV 批量下载 / 查看该批次 |

搜索结果的 `index` 只对应最近一次 `nus_search_papers` 调用。最近一次搜索保存在
`D:\NUS-Library-MCP\last-search.json`，MCP 重启（例如换了一个 Claude 会话）后编号仍然有效。

## 与 Agent 协作（0.3.0）

每开一个 Claude/Codex 会话就会启动一个新的 MCP 进程，所以任务状态不能只放在内存里。
0.3.0 按 Agent 的使用方式做了这些调整：

- **状态落盘**：研究任务写在 `jobs\`，DOI/清单批次写在 `manifest-runs\`，最近一次搜索写在
  `last-search.json`。新会话里 `nus_job_status`、`nus_wait_job`、`nus_list_jobs` 都能读到旧任务；
  进程中途退出的任务显示为 `interrupted`，而不是永远 `running`。
- **等待而不是轮询**：`nus_wait_job` 在服务端每 3 秒检查一次，任务结束或开始等待用户登录时
  立即返回，并给出 `returnedBecause`（`finished` / `needs_user` / `timeout`）。
- **精简输出**：状态默认 `detail="summary"`，只含状态、PDF 路径、分析 JSON 路径和 300 字摘要
  预览（实测一个旧任务从约 3.3 万字符降到约 1.7 千字符）；需要全文段落时传 `detail="full"`。
  搜索结果去掉逐词相关性明细。
- **每个状态都带 `needsUser` 和 `nextStep`**：告诉 Agent 下一步调用哪个工具，或该请用户在
  受管浏览器里完成登录/MFA，而不是指向 GUI 按钮。
- **DOI 列表直接下载**：`nus_download_references` 不需要先写 CSV；文件按标题（无标题时按 DOI）
  命名，已在磁盘上的跳过，报告写在 `manifests\references-<时间>-report.csv`。
- **浏览器恢复**：Chromium 会话中途关闭（用户关窗、崩溃）时自动重开并重试一次；资料夹被另一个
  进程占用时，错误里写明占用者的 pid、程序和启动时间（记录在 `browser-owner.json`）。
- **不再点错论文**：出版商页面上指向其他 PII/DOI 的 PDF 链接（参考文献、推荐文章）不再作为候选。
- **代理检查不堆标签页**：反复调用 `nus_proxy_status` 复用同一个登录页标签。
- **出版商人机验证（Cloudflare「请稍候/Just a moment」、ScienceDirect `cra_js_challenge`）**：这类检查
  针对自动化浏览器，MCP 识别后立即停手，不重试也不尝试绕过；结果带 `botCheck: true` 和已经过 NUS
  代理的 `articleUrl`，由用户在自己的浏览器里下载，再用 `nus_analyze_pdf` 分析。实测 ScienceDirect
  （Elsevier）会触发；ACS、Science、Springer、Wiley、AIP 经代理可以自动下载。
- **多级代理主机名**：NUSearch+ 链接经 `login?url=` 会跳到 `dx.doi.org.libproxy1.nus.edu.sg` 这类多级
  主机名，NUS 通配证书不覆盖，TLS 失败；现在自动改写成 `dx-doi-org.libproxy1.nus.edu.sg` 重试。
- **找 PDF 按钮提速**：一次在页面内读取全部链接再打分，ScienceDirect 页面从约 2 分钟降到 1 秒级。
- **同一资料夹只允许一个进程**：另一个活着的 MCP/GUI 持有资料夹时直接报错，不再启动第二个 Chromium
  （第二个会把请求转交给正在运行的那个，打断它的下载）。

`scripts\agent-smoke.mjs` 在不打开浏览器的前提下走一遍列表、状态、等待和 PDF 分析工具：

```powershell
node scripts\agent-smoke.mjs
```

`nus_download_reference` 与 GUI 的「直接下载」框接受两类目标：裸 DOI（或 `doi.org`
链接，解析为 `https://doi.org/<doi>`）和公网 http(s) 文章地址。两者都必须通过
`isSafeExternalHttpUrl` 检查：非 http(s) 协议、URL 内嵌用户名密码、`localhost`、回环、
私有网段（10/8、172.16/12、192.168/16）、链路本地（169.254/16、fe80::）和唯一本地
IPv6（fc00::/7）一律拒绝，请求不会离开本机。命中后走的是与 `nus_download_paper`
完全相同的采集管线。

### 走 NUS 账号的路由顺序

直连出版商是**匿名访问**：受限论文会安静地返回摘要页，看上去像一次干净的未命中。因此
`nus_download_reference` 固定按以下顺序取全文：

1. **NUS 图书馆代理优先**。`doi.org` 链接先解析到出版商域名，再按 EZproxy 主机改写形式
   访问，例如 `pubs.acs.org/doi/x` → `pubs-acs-org.libproxy1.nus.edu.sg/doi/x`。
   NUS 对 `*.libproxy1.nus.edu.sg` 做了泛解析，这个形式会直接落到授权资源上；
   `login?url=` 形式在遇到未登记主机时会丢弃目标并退回代理菜单，不可靠。
2. **直连兜底**。仅用于代理不服务的主机（政府、高校等公开页面）。

返回值里的 `resolvedVia` 标明这一篇实际走的是 `nus-ezproxy` 还是 `direct`。

`nus_proxy_status` 用于在批量开始前确认代理是否已识别当前 NUS 会话：落在改写后的主机
（如 `pubs-acs-org.libproxy1.nus.edu.sg`）即为已授权；被弹回 `login.libproxy1.nus.edu.sg`
或 ADFS 则未授权，此时受管浏览器会停在该登录页，供用户自行完成登录和 MFA。
NUSearch+ 已登录不等于 EZproxy 会话已建立，两者需要分别确认。

## 本机路径

代码位于：

```text
C:\Users\ASUS\Documents\论文
```

运行时数据全部位于 D 盘：

```text
D:\NUS-Library-MCP\playwright-browsers   Chromium
D:\NUS-Library-MCP\profile               持久化登录会话（敏感）
D:\NUS-Library-MCP\downloads             下载的论文
D:\NUS-Library-MCP\jobs                  批量任务状态快照（JSON）
D:\NUS-Library-MCP\analysis              PDF 筛查结果（JSON）
D:\NUS-Library-MCP\pnpm-store            pnpm 内容存储
D:\NUS-Library-MCP\pnpm-virtual          依赖实体
D:\NUS-Library-MCP\pnpm-cache            pnpm 缓存
D:\NUS-Library-MCP\publisher-templates.json 出版商入口/PDF 文案模板
```

跨项目的全局说明在 `D:\NUS-Library-MCP-README.md`。项目目录中的 `node_modules` 只保留
链接和少量元数据，依赖实体指向 D 盘。

## 接入 MCP 客户端

项目已经安装、编译并下载好 Chromium。通用 MCP 客户端配置见
[`mcp-config.example.json`](./mcp-config.example.json)。如果客户端使用 TOML，可采用等价配置：

```toml
[mcp_servers.nus_library]
command = "C:\\Users\\ASUS\\.cache\\codex-runtimes\\codex-primary-runtime\\dependencies\\node\\bin\\node.exe"
args = ["C:\\Users\\ASUS\\Documents\\论文\\dist\\index.js"]
startup_timeout_sec = 30
tool_timeout_sec = 180

[mcp_servers.nus_library.env]
NUS_MCP_DATA_DIR = "D:\\NUS-Library-MCP"
NUS_MCP_PROFILE_DIR = "D:\\NUS-Library-MCP\\profile"
NUS_MCP_DOWNLOAD_DIR = "D:\\NUS-Library-MCP\\downloads"
PLAYWRIGHT_BROWSERS_PATH = "D:\\NUS-Library-MCP\\playwright-browsers"
```

也可以把 `run-mcp.cmd` 作为启动入口；它会优先使用 `NUS_MCP_NODE`、系统 `node`，最后
回退到本机 Codex 自带的 Node.js。

## 使用流程

1. 让模型调用 `nus_start_login`。
2. 在打开的浏览器里自行完成 NUS 登录和 MFA。
3. 调用 `nus_auth_status`，或直接调用 `nus_search_papers`。
4. 调用 `nus_batch_download`：可传 `indices`，也可省略它并用 `similarity_threshold` 自动
   选择相关论文；默认并发为 1，严格按顺序逐篇处理，也可设置为 1–4，单批最多 50 篇。
   已知 DOI 时改用 `nus_download_references`，跳过检索。
5. Agent 调用 `nus_wait_job`，直至 `completed`、`completed_with_attention` 或 `failed`。
   返回 `needs_user` 时，用户只需在保留页面完成登录，Agent 再次调用 `nus_wait_job` 即可。
6. 单篇临时操作仍可使用 `nus_download_paper`；手动打开 PDF 后可用
   `nus_download_current_pdf` 保存。

示例自然语言请求：

```text
在 NUSearch+ 搜索 "graph neural networks"，只看有在线全文的期刊论文，返回前 5 条。
把相似度不低于 0.55 的结果按顺序逐篇下载，每 2 分钟检查全文链接；下载后筛查并汇总
每篇的摘要、方法、主要结果和结论。
```

## 按参考文献清单批量下载

已有一份参考文献 CSV（需含 `DOI_or_URL` 列，可选 `No`、`Reference`）时，在 GUI 运行的
前提下执行：

```powershell
node scripts\download-manifest.mjs D:\NUS-Library-MCP\manifests\references_manifest.csv
```

脚本先调用 `nus_proxy_status` 做前置检查：代理未识别 NUS 账号时直接中止，避免整份清单
以匿名身份跑完再发现受限论文全部只拿到摘要页。确实只需要开放获取内容时可加
`--allow-anonymous` 跳过该检查。

随后逐行调用 `/api/download-reference`（批量模式下 `keepPageForManualAction=false`，每条
处理完回收标签页，不会像单篇模式那样为人工操作保留页面）。文件按
`<编号>_<首作者><年份>.pdf` 命名，并在清单同目录写出 `*-report.csv` 逐条对账
（`downloaded` / `manual_required` / `failed` / `skipped`），`downloaded` 行的备注记录
实际路由 `via nus-ezproxy` 或 `via direct`。没有 DOI 或链接的行记为 `skipped` 而不是静默
丢弃，报告始终覆盖全部输入行。连续两次浏览器级失败会中止整轮并以非零码退出，而不是把
同一个错误重复记满剩余行。可用 `--out` 指定报告路径、`--port` 指定 GUI 端口。

## 开发与验证

要求 Node.js 20 或更高版本。常用命令：

```powershell
pnpm install
pnpm exec playwright install chromium
pnpm test
pnpm run build
pnpm run gui
```

安装 Chromium 时必须设置：

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = 'D:\NUS-Library-MCP\playwright-browsers'
```

可通过环境变量覆盖默认目录：`NUS_MCP_DATA_DIR`、`NUS_MCP_PROFILE_DIR`、
`NUS_MCP_DOWNLOAD_DIR`、`PLAYWRIGHT_BROWSERS_PATH`。图书馆代理默认
`https://libproxy1.nus.edu.sg`，可用 `NUS_MCP_PROXY_ORIGIN` 覆盖。测试自动化时可设置
`NUS_MCP_HEADLESS=true`；正常登录不要启用 headless。

## 安全与使用边界

- MCP 不读取或保存密码；登录和 MFA 始终由用户在可见浏览器中完成。
- `profile` 可能含有效会话 Cookie，不要提交、同步或分享。
- 支持受控批量任务（单批最多 50 篇、默认顺序执行、并发最多 4）；不会绕过验证码、登录或访问控制。
- 只下载当前账号有权访问的内容，并遵守 NUS Libraries 和出版商的版权、许可及合理使用规则。
