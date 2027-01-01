# 本机共用技能

2027-01-01 更新。57 个包由 Codex 和 Claude 共用一份安装源，GitHub 仓库保存 59 个技能入口。安装和更新见 [维护说明](SHARED_SKILLS.md)。

## 本次合并

- 上一轮发现的 27 个同名差异按包核对。派工脚本路径、自然科学写作主流程和 Figure-Best 编辑器契约采用实测版本。DeckKit 修复、图稿检查、简历 PDF 孤行检查和本机数据库定位等有效内容保留在当前技能。
- 38 份旧版留在固定的 [历史盘点](https://github.com/stloendays/Personal-Skills/blob/110c603ab5d07f7423f4bd4bac79ea3b03989c78/LOCAL_SKILLS.md)。[历史逐文件清单](https://github.com/stloendays/Personal-Skills/blob/110c603ab5d07f7423f4bd4bac79ea3b03989c78/SKILLS_INVENTORY.json) 可定位原版本。图形工具需要匹配的脚本和前端版本，旧工作树或已发布版本使用其对应的历史入口。
- 18 个原先只在 Claude 安装的 Nature 技能现在也在 Codex 共用入口。部分流程需要各自的连接器、账号授权、编辑器或可选依赖。

## 当前目录

| 技能包 | 本机安装入口 |
|---|---|
| [apple-style-trailer](apple-style-trailer/SKILL.md) | agents, claude |
| [cdesktop](cdesktop/SKILL.md) | agents, claude |
| [chrome-autolaunch](chrome-autolaunch/SKILL.md) | agents, claude |
| [claude-house-style](claude-house-style/SKILL.md) | agents, claude |
| [code-video-studio](code-video-studio/SKILL.md) | agents, claude |
| [codex-claude-collaboration](codex-claude-collaboration/SKILL.md) | agents, claude, codex |
| [cpp-tool-engineering](cpp-tool-engineering/SKILL.md) | 存档或项目专用 |
| [delegate-to-claude-code](delegate-to-claude-code/SKILL.md) | agents, claude |
| [dropbox-artifact-roundtrip](dropbox-artifact-roundtrip/SKILL.md) | agents, claude |
| [experiment-gap-planner](experiment-gap-planner/SKILL.md) | agents, claude |
| [figure-studio](figure-studio/SKILL.md) | agents, claude |
| [figure-tweak](figure-tweak/SKILL.md) | agents, claude |
| [junbo-author-profile](junbo-author-profile/SKILL.md) | agents, claude |
| [junbo-cv-tailor](junbo-cv-tailor/SKILL.md) | 存档或项目专用 |
| [junbo-applications](junbo-applications/SKILL.md) | agents, claude |
| [junbo-reporting](junbo-reporting/SKILL.md) | agents, claude |
| [junbo-research-gist](junbo-research-gist/SKILL.md) | agents, claude |
| [junbo-scientific-writing](junbo-scientific-writing/SKILL.md) | agents, claude |
| [matteratlas-dataset-engineering](matteratlas-dataset-engineering/SKILL.md) | agents, claude |
| [modular-slide-builder](modular-slide-builder/SKILL.md) | agents, claude |
| [monitor-script-rules](monitor-script-rules/SKILL.md) | agents, claude |
| [nature-academic-search](nature-academic-search/SKILL.md) | agents, claude |
| [nature-citation](nature-citation/SKILL.md) | agents, claude |
| [nature-data](nature-data/SKILL.md) | agents, claude |
| [nature-downloader](nature-downloader/SKILL.md) | agents, claude |
| [nature-experiment-log](nature-experiment-log/SKILL.md) | agents, claude |
| [nature-figure](nature-figure/SKILL.md) | agents, claude |
| [nature-figures](nature-figures/SKILL.md) | agents, claude |
| [nature-image2ppt](nature-image2ppt/SKILL.md) | agents, claude |
| [nature-literature-pipeline](nature-literature-pipeline/SKILL.md) | agents, claude |
| [nature-paper-card](nature-paper-card/SKILL.md) | agents, claude |
| [nature-paper-to-patent](nature-paper-to-patent/SKILL.md) | agents, claude |
| [nature-paper2ppt](nature-paper2ppt/SKILL.md) | agents, claude |
| [nature-polishing](nature-polishing/SKILL.md) | agents, claude |
| [nature-proposal-writer](nature-proposal-writer/SKILL.md) | agents, claude |
| [nature-reader](nature-reader/SKILL.md) | agents, claude |
| [nature-ref-verifier](nature-ref-verifier/SKILL.md) | agents, claude |
| [nature-response](nature-response/SKILL.md) | agents, claude |
| [nature-reviewer](nature-reviewer/SKILL.md) | agents, claude |
| [nature-shared](nature-shared/SKILL.md) | agents, claude, codex |
| [nature-statistics](nature-statistics/SKILL.md) | agents, claude |
| [nature-writing](nature-writing/SKILL.md) | agents, claude, codex |
| [notion-sync](notion-sync/SKILL.md) | agents, claude |
| [nus-fetch](nus-fetch/SKILL.md) | agents, claude |
| [NUS-research-meeting](NUS-research-meeting/SKILL.md) | agents, claude, codex |
| [pc-cleanup](pc-cleanup/SKILL.md) | agents, claude |
| [personal-world-builder](personal-world-builder/SKILL.md) | agents, claude |
| [promptfoo-evals](promptfoo-evals/SKILL.md) | agents, claude |
| [quiet-debugging](quiet-debugging/SKILL.md) | agents, claude |
| [quiet-mail-forms](quiet-mail-forms/SKILL.md) | agents, claude |
| [rental-house-search](rental-house-search/SKILL.md) | agents, claude |
| [research-brainstorm](research-brainstorm/SKILL.md) | agents, claude |
| [research-upgrade-loop](research-upgrade-loop/SKILL.md) | agents, claude |
| [reverse-engineer-anything](reverse-engineer-anything/SKILL.md) | agents, claude |
| [team-dispatch](team-dispatch/SKILL.md) | agents, claude |
| [tencent-docs](tencent-docs/SKILL.md) | agents, claude |
| [vanda-hpc](vanda-hpc/SKILL.md) | agents, claude |
| [visual-check](visual-check/SKILL.md) | agents, claude |
| [windows-office-toolchain](windows-office-toolchain/SKILL.md) | agents, claude |

[原 VASP 技能名的兼容入口](reproduce-rh-ceo2-vasp/SKILL.md) 指向同一份 NUS 正文。
