# 共用技能维护

本机的正式维护目录是 `D:/Research/Personal-Skills`。Codex、Claude 和 Agents 的安装入口用 Windows 目录联接指向同一个包。相关脚本、参考文件和 `SKILL.md` 一起维护。安装映射见 [SHARED_SKILLS.json](SHARED_SKILLS.json)，[本机技能目录](LOCAL_SKILLS.md) 列出当前包。

## 安装和验证

从同名私有仓库检出代码。在 PowerShell 7 查看安装计划，再应用。

```powershell
pwsh -NoProfile -File .\toolbox\skill-sync\Install-SharedSkills.ps1
pwsh -NoProfile -File .\toolbox\skill-sync\Install-SharedSkills.ps1 -Apply
```

旧入口保存在本机 `.ai-shared/skill-install-backups`。安装记录可定位备份。部署后从新会话或技能发现接口核对技能及实际路径。Nature 包的基线提交见 [安装清单](SKILLS_INVENTORY.json)，上游声明见 [许可文件](third-party-notices/)。

## 更新和发布

1. 在正式目录修改技能包。目录联接让两边读到同一次修改。修改支持资源时核对相对路径和该技能的关键流程。
2. 检查当前任务的技能 diff。暂存明确属于这次更新的包，并提交到私有仓库 `stloendays/Personal-Skills` 的 `main`。有另一次更新先推送时，先核对并合并，然后发布。
3. 核对 GitHub 上的提交与本机预期是否一致。每轮的实施者负责提交和核验。新增技能或安装名称变更时，一起更新安装清单。
4. 凭据、会话、运行日志和个人网盘逐文件清单走各自的本机入口。恢复历史技能时可按 [初次归档](https://github.com/stloendays/Personal-Skills/blob/110c603ab5d07f7423f4bd4bac79ea3b03989c78/LOCAL_SKILLS.md) 定位原版本。

