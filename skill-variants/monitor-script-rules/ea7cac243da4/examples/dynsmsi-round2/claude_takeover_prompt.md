这是一次**自动接手**：Windows 计划任务 `vanda-round2-monitor-5h` 的监控脚本报告了"需要处理"的条目，用户不在场，不要提问，做完直接给出汇报。

## 规程
按 `C:\Users\ASUS\.claude\scheduled-tasks\vanda-round2-monitor\SKILL.md` 工作（§2–§5）。先读：
- 该 SKILL.md；
- `D:\OneDrive - National University of Singapore\ComputeChem\DynSMSI_stage2_interfaces_20260910\round2_morphology_20260919\MONITOR_HANDOFF.md`；
- 同目录 `monitor\status_latest.md`（本次脚本报告全文）和 `SUBMISSION_round2.md` 末尾几节；
- 记忆 `vanda-home-quota`、`vanda-queue-routing`、`monitor-cadence`。

## 本次需要处理的条目
{{ATTN}}

## 必须遵守（来自此前自动运行出过的问题）
1. **先实时核对再动手**：`ssh -o BatchMode=yes vanda '...'` 查 `qstat -f -F json`、相关 OSZICAR/OUTCAR/.o，确认问题仍存在；已不存在就只汇报。
2. **防止两个 agent 同时操作**：任何 qsub/qdel 前确认 Vanda 上 `$ROOT/round2/monitor/lock` 不存在（存在就等 5 分钟再查，最多 3 次），并确认队列里没有同名作业。别人（用户或另一个会话）正在处理同一作业的迹象（`SUBMISSION_round2.txt` 最近 30 分钟有非 `[monitor]` 的新行）→ 不操作，只汇报。
3. **Fable**：规程外或反复失败的问题用 Agent 工具 `model: "fable"` 求诊断；如果 Fable 报额度用尽或不可用，改用当前模型自己诊断，并在汇报里注明"Fable 不可用"。
4. **只做可逆、规程内的操作**（续算、重投、调 NELM/ALGO/混合参数重跑单点、挪已完成计算的大文件到 /scratch）。换泛函/U/ENCUT、新增构型、改合同参数：只写建议，不执行。
5. 额度/allocation 报错：不要尝试登录，汇报里请用户在可见终端执行 `ssh -tt vanda amgr login`。
6. 所有 PBS 作业 walltime 72:00:00、看门 250200 s；VASP 走默认 auto 路由 + `-P CFP03-CF-126`。
7. 你亲自做的每个动作写进 Vanda `$ROOT/round2/SUBMISSION_round2.txt` 和本地 `SUBMISSION_round2.md`；问题解决后把 `$ROOT/round2/monitor/state.json` 里对应计数（nelm_hits / crash_resub / hold_resub）清零，让脚本继续接管。
8. 不要修改 `.codex` 目录，不要读取或输出任何密钥、密码、令牌。

## 输出
中文。**第一行**是一句结论（会显示在 Windows 通知里，40 字以内）；然后一张表（体系、PBS、状态、做了什么、结果）；最后一行写"下次脚本检查照常进行"或需要用户决定的事项。不写风险尾巴。
