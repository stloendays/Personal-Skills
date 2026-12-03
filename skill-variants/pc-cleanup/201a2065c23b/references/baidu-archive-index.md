# 百度网盘归档索引

最近目录核对日期为 **2026-12-03**。查找某个文件时，先查逐文件索引，再按该行的网盘路径核对实际条目。本机逐文件索引位于 `C:\Users\ASUS\.agents\skills\pc-cleanup\references\baidu-archive-files.tsv`。

## 查找与恢复

在本机按文件名、原路径、工程名、网盘路径或 SHA-256 搜索。网盘路径带有实际文件名，fs_id 可用于工具定位。有同名文件时优先匹配原路径与字节数，下载后可用本地记录的 SHA-256 核对。

~~~powershell
$index = 'C:\Users\ASUS\.agents\skills\pc-cleanup\references\baidu-archive-files.tsv'
rg -inF -- 'Tony.zip' $index
rg -inF -- 'PUR_NEW_panels_v2.opju' $index
~~~

- 原路径中的「原压缩包路径::包内成员」表示该成员已单独归档。多个不同原路径可能共用一个云端对象，恢复时按各自原路径放回。
- 完整保留的 ZIP、TAR 和 Git bundle 以包为单位索引。需要查包内文件时按索引定位压缩包，再查看包内目录。
- 百度 MCP 的 file_list 按页返回。使用条目父目录查询，中文路径按工具要求编码，保留服务端返回的原始路径和文件名。找不到时检查其他页、同批清单和该文件的历史记录。
- 原路径为空表示当前列表确认了云端文件，原始位置缺少来源记录。

| evidence 字段 | 依据 |
|---|---|
| live_listed_YYYYMMDD | 当日云端列表匹配该路径与字节数，记录了 fs_id。SHA-256 栏来自本地源文件 |
| verified_at_upload | 当时的上传回执与独立列表核验匹配 |
| historical_upload_log | 历史清理日志标为已上传，按原日志查找后再查当前云端 |
| needs_lookup_not_listed | 历史日志记录的具体路径在本次完整父目录列表中未出现 |
| needs_lookup_size_changed | 云端现有对象的大小与旧回执不同，需核对版本 |
| legacy_path_needs_lookup | 原归档说明记有路径，当前 MCP 查询未确认该位置 |

## 新归档的存储方式

- 普通清理批次使用网盘根目录下的 **/电脑清理归档_YYYYMMDD/**。按内容放入 **旧安装包/**、**文档历史版本/**、**求职简历历史版本/**、**WPS自动备份/**、**解压归档/**、**快照压缩包/**，或同一批次下明确命名的项目目录。需要区分本地来源时用「D_Download」「C_Downloads」等子目录，并在索引写完整原路径。
- 文档和小型历史包按原相对结构存放，优先展开归档。几千个成员的快照、已有完整交付包或 Git bundle 可原样保存。把保留为包的情况写在批次说明里。
- 已有项目归档与增量备份沿用原目录。之前的文件留在记录的网盘位置。先按索引与云端清单检查重名和重复内容，复用已确认的副本。同名新版本使用可区分的版本名。
- 本机上传走 mcp__baidu_netdisk_local_uploader__upload_file。remote_path 填**目录**，让上传工具附加文件名。从返回结果读取实际完整路径，再用独立列表检查文件名、大小和 fs_id。已在服务器上的 Vanda 文件使用相应的远程上传工具。
- 每批保留逐文件清单，通常为批次目录根下的 **ARCHIVE_LOG.tsv**，大型项目可用实际归档中命名的 JSON 清单。上传及核验完成后，把源路径、实际网盘完整路径、字节数、本地 SHA-256（可取得时）、fs_id、核验状态及来源写入本地总索引。更新下表对应批次，已有条目继续对应原云端路径。
- 已去重的原路径各留一行，映射到同一个网盘对象。上传拒收、失败、仅计划或单纯本地清理的内容留在批次本地记录，已有云端副本按证据登记。

## 历史归档位置

| 批次或来源 | 百度网盘位置 | 存放内容和查找入口 |
|---|---|---|
| 2026-10-04 电脑清理 | /电脑清理归档_20261004/ | 旧安装包（Origin、Cisco、Materials Studio、OfficeSetup、网易云音乐等）、Gist 与课程文档、历史简历、WPS 自动备份、展开的 Catalyst Economic Leverage 快照。Tony.zip 保留整包，路径为 /电脑清理归档_20261004/快照压缩包/Tony.zip。根目录 ARCHIVE_LOG.tsv 有逐件记录 |
| 2026-10-19 微信导出 | /来自：mcp_server/微信聊天记录备份_2026-10-19/ | WeChat-all-JSON-2026-10-19.zip、WeChat-all-HTML-2026-10-19.zip、SHA256SUMS.txt、导出核验及资料概要。当前两份 ZIP 及其辅助记录已列入逐文件索引 |
| 2026-10-22 Vanda 旧材料 | /来自:mcp_server/Vanda_home_archive_20261022/ | 本地旧说明记录三份 TAR，覆盖 QoI-JHTDB、QoI-QSQ-opt、qoi-ffcz 及 WPI/JHTDB scratch。第一份 TAR 的记录路径有一层同名目录。本次查询未确认此旧位置，逐文件索引保留旧路径与 SHA-256 |
| 2026-10-23 PUR-NEW 构建快照 | /电脑清理归档_20261023/ | 快照压缩包/_purnew_wt_20261008.zip，7,362 个成员的快照整包。根目录 ARCHIVE_LOG.tsv 有原路径、SHA-256 和归档记录 |
| 2026-11-11 第一批旧项目 | /电脑清理归档_20261111/ | NCE历史构建/、QoI历史输出/、Codex历史科研输出/。根目录的 ARCHIVE_MANIFEST.json 和 CODEX_ARCHIVE_MANIFEST.json 记录文件，RESTORE_PROJECTS.md、CLAUDE_WORKTREE_RESTORE.json 记录恢复方式。云端已有单份历史会话导出的元数据也已登记 |
| 2026-11-11 第二批早期项目 | /电脑清理归档_20261111/第二批早期项目/ | 计算化学/含早期 ComputeChem、Stage1与早期CIF、旧 WPS 复现材料。DuskLake旧版本与未合并历史/含 3 个旧版程序和 DuskLake-release.bundle、DuskLake-film.bundle。EARLY_ARCHIVE_MANIFEST.json、STAGE1_ARCHIVE_MANIFEST.json 对照原路径，OTHER_WORKTREE_RESTORE.json 记录 Git 恢复方式 |
| 2026-11-15 工具发布 | /Personal-Skills/releases/tools-2026.11.15/ | cdesktop-launcher-2026.11.15.zip 和 .zip.sha256，亦可按同名 GitHub release 查找 |
| 2026-12-02 电脑清理 | /电脑清理归档_20261202/ | 文档历史版本/Gist/ 中有 Gist 工作文档 v5 (2026-09-16).docx。文档历史版本/Origin工程备份/ 中有 PUR_NEW_panels.opju、PUR_NEW_panels_v2.opju、RdYlBu_figure_set.opju。根目录 ARCHIVE_LOG.tsv；5 个文件均已用当前列表核对 |

### 既有备份和其他恢复入口

- 用户自己的微信电脑版部分备份在 **/来自：本地电脑/VX聊天记录/xwechat_files/**，当前已见 Backup、all_users 和账户目录，账户 msg 目录里有 attach、file 和 migrate。微信手机端的图片备份在 **/来自：微信备份/**。这两个位置用于对照原有备份覆盖。
- 2026-10-04 的私有 GitHub 归档 **stloendays/PC-Archive-20261004** 存有该批大量小文件的旧项目历史，包括 QoI-mechanism 项目副本。去该批本地 ARCHIVE_LOG.tsv 查标为 pushed 的项目。
- 2026-12-03 QoI 清理为本地回收站处理，原路径和依据在 D:\Research\QoI-local-results\20261130\清理说明_20261203.md 和同目录 QOI_DELETION_LOG_20261203.tsv。

### 本机原始记录

| 批次 | 本机证据位置 |
|---|---|
| 2026-10-04 | C:\Users\ASUS\Downloads\disk_audit_20261004\ARCHIVE_LOG.tsv |
| 2026-10-19 微信 | D:\WeChatDataBackup\2026-10-19\cloud_verification.json 和 SHA256SUMS.txt |
| 2026-10-22 Vanda | D:\Research\vanda_home_archive_20261022\MANIFEST.txt 和 SHA256SUMS.txt |
| 2026-10-23 | C:\Users\ASUS\Downloads\disk_audit_20261022\ARCHIVE_LOG.tsv，目录名用扫描日 |
| 2026-11-11 | D:\Research\cleanup_audit_20261111\ 下的清单与回执。第二批记录在同目录 phase2\ |
| 2026-11-15 工具 | D:\Research\Personal-Skills\toolbox\releases\tools-2026.11.15.md |
| 2026-12-02 | C:\Users\ASUS\Downloads\pc_cleanup_audit_20261202\ARCHIVE_LOG.tsv，同目录的 DELETION_LOG_20261203.tsv 记录后来本地删除 |

旧 Gist 文档的两个 D_Download 日志路径本次未列出。同版本命名、同体积的文件可在该批 **文档历史版本/C_Downloads/** 查找，两个路径在索引分别标注证据。
