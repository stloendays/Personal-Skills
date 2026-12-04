# Before / after examples

Each pair shows the same content written two ways. "Before" is a composite of drafts Claude sent back; "after" is the
form the user accepts. Numbers are taken from real cases (2026-11/12) and only illustrate the shape.

## 1. Progress report to the user

**Before**

> 我首先检查了 figures/ 目录和 figures.py，发现图的样式存在一些问题。接下来我重新绘制了图 2 和图 4，并对版式做了初步
> 调整。目前看效果可能比之前好一些，但还需要进一步检查。另外需要注意的是，图 3 的结构式可能还存在比例问题，SI 的图
> 暂时还没有处理。如果您需要，我也可以继续修改其他图、调整配色或者重新生成 PDF。

**After**

> **图 2、图 4 已按 figure-studio 规范重画，`lint.py` 0 条报警，PDF 第 4–6 页渲染核对过。**
>
> | 图 | 改了什么 | 对照 |
> |---|---|---|
> | 图 2 | 新增配对差值面板：聚酯高于聚醚 12/12 | `C:\...\figure_comparisons\Fig2_before_after.png` |
> | 图 4 | 同一面板画 ±1 和 ±3 °C；失败格改为红色 | `C:\...\figure_comparisons\Fig4_before_after.png` |
>
> 图 3 和 S1–S3 下一轮改，结构式统一用 `chem.py` 的 2.6 mm 键长。

What changed: outcome and check first; one table with numbers and full paths; what is left is one factual line; no
process narration, no hedges, no offer menu.

## 2. A decision the user has to make

**Before**

> C14 的重跑出现了问题，现在有两个选择：
> A. 停掉当前作业，从第 188 步重新开始；
> B. 让当前作业继续跑。
> 请问您希望选择哪一个？

**After**

> **建议停掉 1659570，从第 188 步接续（选 A）。** 重跑已用 3 h 只走了 3 步，追回第 188 步还要约 2.5 天机时；第 188 步
> 全带最大力 0.42 eV/Å，比第 224 步的 0.60 更好，最后 36 步一直在振荡。停作业前先拿监控锁，WAVECAR 用 `qdel` 保留。
> 回复"停"我就执行。

What changed: recommendation first; the three numbers that settle it; what the action overwrites and how that is
protected; one-word reply path.

## 3. Status claim

**Before**

> 相关决定已记入 DECISIONS.md，状态文件也已更新。

**After** (written only after opening both files)

> `D:\Research\X\DECISIONS.md` 新增第 14 条（commit `a1b2c3d`）；`PROJECT_STATE.md` 的"下一步"改为重跑 C9。

## 4. Message the user forwards to the advisor

**Before**

> 老师好，S6 的 P1 gate 在冻结口径下差 0.4 个百分点没通过，可能是因为 C4a 的数据量较少，目前只能算初步结果，后续还需
> 要进一步验证。

**After**

> 老师好，按事先确定的方案，第二项指标为 79.6%，比通过线 80% 低 0.4 个百分点，其余三项均通过。下一步用新增的 40 个样本
> 复核这一项，周五前给结果。

What changed: no internal codes or process words; the exact number and threshold; the next action with a date instead
of a hedge. (Internal reports to the advisor state a failed gate as it is; the manuscript follows its own rules.)

## 5. Manuscript sentence

**Before**

> Although our dataset contains only one commercial polyol per class and may not generalize, the results suggest that…

**After**

> Across the three polyol classes (one commercial product each), a single reading plus two same-polyol reference
> curves placed 74 of 86 measured crossings within ±3 °C.

What changed: the scope fact stays (it defines the claim) and moves into the sentence that states the result; the
concession and the hedge go.

## 6. Figure critique given to another agent

**Before**

> 图有点丑，配色不太协调，建议再优化一下排版。

**After**

> 1. `print_style()` 把全部文字设成 8 pt、全部线 ≥1 pt，层级被抹平。删掉，只用 `style.py` 的 `RC`。
> 2. 青色在 5 张图里表示 5 种东西。颜色只编码 polyol：聚醚 `#5A6480`、聚酯 `#5E7A52`、聚碳酸酯 `#B0703F`。
> 3. Fig. 1 两行之间空 20 mm，c 面板缩进。用 `Page(183, h)`，h 取刚好装下内容的高度。

What changed: each point names the cause, the file or function, and the exact fix.

## 7. Code change summary

**Before**

> 我重构了数据加载模块，增加了完善的错误处理和输入校验，并添加了单元测试以确保稳健性。

**After**

> `loader.py`：缺失列在入口报错一次（第 12 行），删去 4 处重复判空；`resume_neb()` 改为从最新完整 CONTCAR 接续。
> 回放 11-10 的重排案例：恢复的是第 188 步构型。`git diff --stat`：2 files, +18 −41。

What changed: the specific behaviour that changed and the replay that proves it; fewer lines, not more defences.
