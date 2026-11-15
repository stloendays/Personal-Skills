# NUS 论文下载器（nus-fetch）

`SKILL.md` 是 agent 使用说明；[`tool/`](tool/README.md) 是本机 `D:\Tools\nus-fetch` 的完整可复用源码快照（2026-11-15），包含菜单、命令行、下载与归档逻辑、回归测试和依赖清单。

另一个已有工具 [`mcp/nus-library-mcp`](../mcp/nus-library-mcp/README.md) 提供 NUSearch+ 网页界面和 MCP 接口。两者独立保存。本次核对，已有 MCP 归档文件与本机 `C:\Users\ASUS\Documents\论文` 对应文件哈希一致。

## 安装到 D 盘

把 `tool/` 中的文件复制到 `D:\Tools\nus-fetch`。已有工具时先备份同名源码，保留现有环境。新机器使用已安装的 Python 创建环境：

```powershell
& 'D:\Research\CatalystForge\.venv\Scripts\python.exe' -m venv 'D:\Tools\nus-fetch\.venv'
& 'D:\Tools\nus-fetch\.venv\Scripts\python.exe' -m pip install -r 'D:\Tools\nus-fetch\requirements.txt'
```

工具使用本机 Chrome（Playwright `channel="chrome"`），请先安装 Chrome。双击 `NUS论文下载器.bat`，首次在本机菜单中保存账号并完成 MFA。账号凭据留在 Windows Credential Manager；浏览器状态、cookie 和论文 PDF 不入库。菜单默认输出目录可在 `menu.ps1` 的 `$OUT` 中调整。

## 验证

```powershell
& 'D:\Tools\nus-fetch\.venv\Scripts\python.exe' 'D:\Tools\nus-fetch\test_collect.py'
```

测试采用临时目录和独立 keyring 名称，不触及真实登录。`test_assist.py` 另外提供本地假出版商的浏览器测试；它会打开 Chrome。本次发布运行归档回归测试及语法检查。
