# Brainstorm memo and scorecard templates

## Chinese memo to the user (numbers first)

```
## 头脑风暴：<课题> 下一步（YYYY-MM-DD）

**瓶颈在哪**（按真实总体加权）
| 组成部分 | 份额 | 现有方法在这部分的表现 |
|---|---|---|
| … | …% | … |

**候选方向**（每个一句：机制 → 打哪块瓶颈 → 哪个数字会动）
| 方向 | 机制 | 预估增益（由现有数字算） | 最强对照（已实测） | 算力 | 否决检验 | 选？ |
|---|---|---|---|---|---|---|

**开发数据原型**（只用开发集；完整流程；计入全部附加字节）
- …

**建议**：做 1–3 个；理由一句；放弃的方向各一句理由。
**新意定位**：最接近的 3–5 篇及一句话区别。
```

Write only facts and numbers. No hedging words, no limitations tail. Decisions that belong to the user or the advisor
go in one short paragraph of questions.

## Scorecard columns (English plan file)

| column | content |
|---|---|
| direction | short name (D1, D2, …) |
| part of the method | allocation, container, predictor, contract, cohort, estimator, … |
| mechanism | one sentence |
| bottleneck cell | from the Step 1 table, with its share |
| expected gain | arithmetic from existing numbers, e.g. 1/(0.806/1.6 + 0.194/5) |
| strongest baseline | the measured competitor and its number |
| compute | where (laptop dev / server), how long, how many jobs |
| kill test | the dev measurement that would drop it |
| development evidence | what the prototype showed, with side information counted |
| risk | the one thing most likely to break it |
| chosen | yes/no + one-line reason |

## Plan file skeleton (handed to research-upgrade-loop)

```
# <Topic> plan (YYYY-MM-DD)
Request: 「user's words」. Branch …, worktree …. Protocols, code and tests are committed before any confirmatory run.

## 1. Where the current result's cost/error sits     (bottleneck table)
## 2. Directions                                       (scorecard; dropped ones with reasons)
## 3. Studies                                          (question, cohort, arms, criteria per study)
## 4. Execution                                        (server, monitor, finalization)
## 5. Deliverables
```
