# 百度网盘 Token 获取与续期

归档日期：2026-11-15。完整保留当前桌面工具的五个源码文件；双击 `baidu_token.bat` 打开中文菜单。Windows PowerShell 5.1、Windows Forms 和当前用户 DPAPI 为运行依赖，无需另装 Python。

## 两种授权方式

| 方式 | 菜单 | 行为 |
|---|---|---|
| 个人直接授权 | 2 / 4 | 打开百度授权网页；用户登录并确认后，在本机窗口粘贴 token 或结果网址；工具验证、加密保存并写入用户环境变量。此方式没有 refresh token，到期需要重新授权。 |
| 自有应用自动续期 | 5 | 打开应用管理网页，在本机隐藏字段中填写 AppKey / SecretKey；自动复制设备授权码、打开确认网页、轮询取回授权结果；成功后注册每日 09:30 及用户登录时的续期检查。 |

高级模式在到期不足七天或验证失败时尝试 refresh token 续期。首次登录、授权确认与 MFA 由用户完成。个人方式使用源码中注明的公开 OAuth client ID，不需要自己的应用密钥。

```powershell
.\baidu_token.bat status
.\baidu_token.bat personal
.\baidu_token.bat setup
.\baidu_token.bat refresh
.\baidu_token.bat refresh -Force
```

## 安装和保存位置

将五个文件放在同一个固定目录后双击 BAT 即可。注册计划任务后不要移动该目录；移动时从新位置重新运行 `setup` 更新任务路径。

- 状态和加密凭据：`%LOCALAPPDATA%\BaiduTokenRefresh`。这些运行时文件不属于发布包。
- MCP 读取的用户环境变量：`BAIDU_NETDISK_ACCESS_TOKEN`。
- 计划任务：`BaiduNetdiskTokenRefresh`。
- Token 更新后完全退出并重新打开 Claude / Codex，让新 MCP 进程读取环境变量。

错误输出经过处理，避免打印携带密钥的请求 URL。请勿把 token、应用密钥、授权结果网址或本地凭据目录提交 Git。

## 发布核验

发布前检查 PowerShell 语法、BAT ASCII 编码、中文 PowerShell BOM，并用虚拟 token 测试结果网址解析。归档核验不重新执行真实授权或变更用户计划任务；实际授权结果由本机 `status` 和百度接口验证。
