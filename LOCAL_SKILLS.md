# 本机技能盘点

核对日期为 2026-12-03。安装位置按当前 Windows 用户目录统计。各目录的技能数有交集。

- 安装位置数量为 Codex 4, Claude 48, Shared Agents 29。合并 VASP 的两个历史名称后，三个目录共 49 个不同技能名。
- 仓库保存 40 个技能条目的正文或本地版本，其中 38 份差异版本有独立目录。
- 按文件相对路径和 SHA-256 确认 18 组重复；27 个名字对应多份不同本地内容。
- [SKILLS_INVENTORY.json](SKILLS_INVENTORY.json) 记录每个版本的来源、仓库存储路径和逐文件摘要。文本摘要统一换行。需要恢复某个版本时，按对应记录的文件清单取文件。

## 安装差异

仅在 Claude 私有技能目录发现的 18 项都是 Nature 系列。

`nature-academic-search`, `nature-citation`, `nature-data`, `nature-downloader`, `nature-experiment-log`, `nature-figure`, `nature-image2ppt`, `nature-literature-pipeline`, `nature-paper-card`, `nature-paper-to-patent`, `nature-paper2ppt`, `nature-polishing`, `nature-proposal-writer`, `nature-reader`, `nature-ref-verifier`, `nature-response`, `nature-reviewer`, `nature-statistics`。

Claude 同时也在共享 Agents 目录中发现的技能有 28 项。使用情况取决于会话，本表描述可见的安装位置。

## 技能和归档入口

| 技能 | 安装目录 | 正文及差异版本 |
|---|---|---|
| `apple-style-trailer` | Claude, Shared Agents | [正文](apple-style-trailer/SKILL.md) · [Shared Agents 版本](skill-variants/apple-style-trailer/2d059b5b7d8e/SKILL.md) |
| `cdesktop` | Claude, Shared Agents | [正文](cdesktop/SKILL.md) |
| `chrome-autolaunch` | Claude, Shared Agents | [正文](chrome-autolaunch/SKILL.md) · [Shared Agents 版本](skill-variants/chrome-autolaunch/d988d368d779/SKILL.md) |
| `code-video-studio` | Claude, Shared Agents | [正文](code-video-studio/SKILL.md) · [Shared Agents 版本](skill-variants/code-video-studio/e79e92ed4cf8/SKILL.md) |
| `codex-claude-collaboration` | Claude, Codex | [正文](codex-claude-collaboration/SKILL.md) |
| `cpp-tool-engineering` | 项目或仓库 | [正文](cpp-tool-engineering/SKILL.md) |
| `delegate-to-claude-code` | Claude, Shared Agents | [正文](delegate-to-claude-code/SKILL.md) · [Shared Agents 版本](skill-variants/delegate-to-claude-code/b6159dc5a81b/SKILL.md) |
| `dropbox-artifact-roundtrip` | 项目或仓库 | [正文](dropbox-artifact-roundtrip/SKILL.md) |
| `experiment-gap-planner` | 项目或仓库 | [正文](experiment-gap-planner/SKILL.md) |
| `figure-studio` | Claude, Shared Agents | [正文](figure-studio/SKILL.md) · [Claude 版本](skill-variants/figure-studio/480c34fd5ba0/SKILL.md) · [Shared Agents 版本](skill-variants/figure-studio/621948c6134c/SKILL.md) |
| `figure-tweak` | Claude, Shared Agents | [正文](figure-tweak/SKILL.md) · [Claude / FigureTweak 版本](skill-variants/figure-tweak/7c25e422bdea/SKILL.md) · [FigureTweak-editor2 版本](skill-variants/figure-tweak/b2f909cde2a1/SKILL.md) · [FigureTweak-editor 版本](skill-variants/figure-tweak/e0a77b487712/SKILL.md) |
| `junbo-author-profile` | Claude, Shared Agents | [正文](junbo-author-profile/SKILL.md) |
| `junbo-cv-tailor` | 项目或仓库 | [Tony 版本](skill-variants/junbo-cv-tailor/14acbafa7978/SKILL.md) · [Personal-Skills local 版本](skill-variants/junbo-cv-tailor/7f0c4f929bc9/SKILL.md) |
| `junbo-job-apply` | Claude, Shared Agents | [正文](junbo-job-apply/SKILL.md) · [Shared Agents 版本](skill-variants/junbo-job-apply/e397fcc2ef94/SKILL.md) |
| `junbo-reporting` | Claude, Shared Agents | [正文](junbo-reporting/SKILL.md) · [Shared Agents 版本](skill-variants/junbo-reporting/cb35dc981851/SKILL.md) |
| `junbo-research-gist` | 项目或仓库 | [正文](junbo-research-gist/SKILL.md) |
| `junbo-scientific-writing` | Claude, Shared Agents | [正文](junbo-scientific-writing/SKILL.md) · [Shared Agents 版本](skill-variants/junbo-scientific-writing/0835311d21c6/SKILL.md) · [PUR-NEW 版本](skill-variants/junbo-scientific-writing/d4d2bcb17579/SKILL.md) |
| `modular-slide-builder` | 项目或仓库 | [正文](modular-slide-builder/SKILL.md) |
| `monitor-script-rules` | Claude, Shared Agents | [正文](monitor-script-rules/SKILL.md) · [Shared Agents 版本](skill-variants/monitor-script-rules/339eda05109f/SKILL.md) · [Claude 版本](skill-variants/monitor-script-rules/ea7cac243da4/SKILL.md) |
| `nature-figures` | Claude, Shared Agents | [正文](nature-figures/SKILL.md) |
| `nature-paper-to-patent` | Claude | [正文](nature-paper-to-patent/SKILL.md) |
| `nature-polishing` | Claude | [正文](nature-polishing/SKILL.md) |
| `nature-shared` | Claude, Codex | [正文](nature-shared/SKILL.md) |
| `nature-writing` | Claude, Codex, Shared Agents | [正文](nature-writing/SKILL.md) · [Shared Agents 版本](skill-variants/nature-writing/482cc4e25f9f/SKILL.md) · [Claude 版本](skill-variants/nature-writing/faf2a83ef04a/SKILL.md) |
| `notion-sync` | Claude, Shared Agents | [正文](notion-sync/SKILL.md) · [Shared Agents 版本](skill-variants/notion-sync/2c90885e1067/SKILL.md) |
| `nus-fetch` | Claude, Shared Agents | [正文](nus-fetch/SKILL.md) · [Claude 版本](skill-variants/nus-fetch/0201266f952f/SKILL.md) · [Shared Agents 版本](skill-variants/nus-fetch/f996396a72ef/SKILL.md) |
| `NUS-research-meeting` | Claude, Codex, Shared Agents | [正文](NUS-research-meeting/SKILL.md) · [Claude 版本](skill-variants/nus-research-meeting/0cb8bbc7a053/SKILL.md) · [Codex 版本](skill-variants/nus-research-meeting/136563b36424/SKILL.md) · [Shared Agents 版本](skill-variants/nus-research-meeting/a42d941ce58e/SKILL.md) |
| `pc-cleanup` | Claude, Shared Agents | [正文](pc-cleanup/SKILL.md) · [Shared Agents 版本](skill-variants/pc-cleanup/201a2065c23b/SKILL.md) · [Claude 版本](skill-variants/pc-cleanup/c0335e4f606b/SKILL.md) |
| `personal-world-builder` | Claude, Shared Agents | [正文](personal-world-builder/SKILL.md) · [Shared Agents 版本](skill-variants/personal-world-builder/8b43cbfde8f3/SKILL.md) |
| `quiet-debugging` | Claude, Shared Agents | [正文](quiet-debugging/SKILL.md) · [Shared Agents 版本](skill-variants/quiet-debugging/73da2b1d1d3a/SKILL.md) |
| `quiet-mail-forms` | Shared Agents | [正文](quiet-mail-forms/SKILL.md) |
| `rental-house-search` | 项目或仓库 | [正文](rental-house-search/SKILL.md) |
| `research-brainstorm` | Claude, Shared Agents | [正文](research-brainstorm/SKILL.md) · [Shared Agents 版本](skill-variants/research-brainstorm/8588240076c8/SKILL.md) |
| `research-upgrade-loop` | Claude, Shared Agents | [正文](research-upgrade-loop/SKILL.md) · [Shared Agents 版本](skill-variants/research-upgrade-loop/49f765a16cf6/SKILL.md) · [Claude 版本](skill-variants/research-upgrade-loop/7ba77d6424dc/SKILL.md) |
| `reverse-engineer-anything` | Claude, Shared Agents | [正文](reverse-engineer-anything/SKILL.md) · [Shared Agents 版本](skill-variants/reverse-engineer-anything/dd30e8513dac/SKILL.md) |
| `team-dispatch` | Claude, Shared Agents | [Shared Agents 版本](skill-variants/team-dispatch/3ee7cd5a4905/SKILL.md) · [Claude 版本](skill-variants/team-dispatch/b929b82f1054/SKILL.md) · [正文](team-dispatch/SKILL.md) |
| `tencent-docs` | Claude, Shared Agents | [Shared Agents 版本](skill-variants/tencent-docs/966cc18ff372/SKILL.md) · [正文](tencent-docs/SKILL.md) |
| `vanda-hpc` | Claude, Shared Agents | [Shared Agents 版本](skill-variants/vanda-hpc/5b8c600380e2/SKILL.md) · [正文](vanda-hpc/SKILL.md) |
| `visual-check` | Claude, Shared Agents | [正文](visual-check/SKILL.md) |
| `windows-office-toolchain` | Claude, Shared Agents | [Shared Agents 版本](skill-variants/windows-office-toolchain/6b11b1d4f1e6/SKILL.md) · [正文](windows-office-toolchain/SKILL.md) |

## 平台和上游技能

Nature、AICC 和 REA 的上游来源、已核对的提交和安装映射在 JSON 清单中。与上游相同的安装件通过固定提交恢复；本机有差异的版本随本仓库归档。Codex 内置和平台同步技能按名称留在清单，由各平台恢复。

- [Nature Skills 源码](https://github.com/Yuan1z0825/nature-skills) · [REA 源码](https://github.com/morluto/rea) · [AICC 源码](https://github.com/JCLiuGroup/AI-Computational-Chemist)
- [Nature 许可声明](third-party-notices/nature-skills.LICENSE) · [REA 许可声明](third-party-notices/rea.LICENSE)

归档范围是技能文件和其支持资源。运行缓存、会话、凭据文件及本机旧备份保留在各自原位置。

清理技能所用的 Baidu 逐文件明细是本机运行数据。对应归档版本保留本机索引定位，备份中省略逐文件明细正文。
