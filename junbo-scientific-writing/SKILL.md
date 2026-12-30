---
name: junbo-scientific-writing
description: Publication-first manuscript writing, auditing, and export rules for Junbo Tong's papers — claim-evidence discipline, statistics and equation-code parity, main text/SI/provenance separation, scope framing without disclaimers, no pre-registration wording, Word/Google Docs export. Use for manuscripts, abstracts, SI, cover letters, advisor-facing text, and natural English public-facing science articles, explainers, essays, and commentary (写论文、改稿、润色、非学术英文文章).
---

## Default visual standard

Use pure black (#000000) text on white (#FFFFFF) surfaces in all new or revised deliverables, including headings, body text, captions, table labels, links, footnotes, axes, tick labels, legends, and annotations. Use typographic hierarchy, spacing or underlining rather than gray or tinted text. Retain meaningful colored data marks, brand logos and small intentional accents; use explicitly requested exceptions only when necessary. Verify actual rendered text colors and backgrounds before delivery, including mobile views and exports where applicable.

# Junbo Scientific Writing

## 最高优先级个人风格设定（用户明确指定，2026-11-10）

- 论文的视觉风格按目标期刊和投稿阶段确定（用户明确更新，2026-12-03）。先核对期刊当前指南或模板，再设置正文、SI、表格和插图的字体、字号、行距、版心与栏宽、图注、配色和线宽。区分期刊规定与作者自行选择的排版。导出后按实际页面尺寸检查图中文字、上下标、符号、表格、分页和图注，在符合期刊要求的范围内延续作者已有风格。
- 按研究对象和测量设计安排全套插图。能够解释材料身份或测量过程时，用来源可查的分子结构或重复单元、分子式、装置、试样、显微图或原始读数配合对应数据。[Figure Studio 的组图案例](../figure-studio/references/composition.md#objects-and-measurements-in-a-figure-set)
- 延续用户前面已采用的主题、字体、字号层级、版式、配色与讲话风格。编辑前先查看用户最新版本，以其作为样式基准；新增内容融入原有表达与视觉体系。用户明确要求换风格时再调整。
- 表达自信、直接、平实，先讲成果及其意义。禁止防御性写作、自我贬低和自降身价；完成一项陈述后，避免追加“暂时还不能确定”“还不能说明”“只能算初步”等自我削弱的尾句。
- 优先使用正面、主动句，减少反复使用“不”“不能”“并非”“不是……而是……”及英文 not/only 等否定或限制式措辞。把待办直接写成下一步行动，把范围写进准确的研究对象、条件和数值定义。
- 保持事实与数字准确；实验结果按实际指标陈述。信心通过清楚、有依据的结论体现，计划与已完成成果分别准确表达。
- 中文论文、摘要和研究汇报采用成熟的学术中文。正文与图注不用“冻结”“口径”“哈希”及同类内部流程用语。用具体的分析方法、比较条件、误差指标和容差说明研究范围；文件校验等细节留在研究记录。
- 对已有证据支持的发现和意义直接陈述，避免用过度谨慎的措辞冲淡结论。实际完成的研究按结果写，拟做的研究按计划写；只交代会改变科学解释的必要条件。
- 主动挖掘结果背后的科学意义，将不可避免局限性转化为适用条件、机制发现和研究特点。
- 本设定为用户指定的最高优先级个人风格偏好，覆盖本技能内冲突的旧风格惯例，适用于聊天、讲解、汇报、Gist、计划书与稿件；遵循当前明确任务范围。


## Choose the writing mode

- **Non-academic English articles (2026-12-28):** For public science communication, explanatory, opinion, and commentary writing, read [`references/non-academic-english.md`](references/non-academic-english.md) before drafting or editing. Follow the reference essay's natural, accessible and evidence-led progression rather than manuscript formality. It includes ten original before/after examples and a paragraph-level model. Use the user's own content and verified evidence; honor any independent-authoring restrictions.
- **Formal academic writing:** For research manuscripts, abstracts, SI, submission letters and advisor-facing scientific text, apply the manuscript workflow below. The public-writing mode does not replace journal conventions or evidence standards.

Treat the manuscript as a scientific evidence product, not a prose product. Freeze the scientific story, evidence hierarchy, statistics, notation, and figure logic before polishing sentences.

## 1. Source-of-truth hierarchy

Use this order whenever manuscript artifacts disagree:

1. Verified raw/processed data and frozen experimental records.
2. Analysis code and regenerated numerical outputs.
3. Audited main-branch manuscript and SI.
4. Rendered figures and tables generated from versioned analysis outputs.
5. Word/Google Docs exports.
6. Older drafts, branches, notes, chat prose, and stylistic references.

Never let an older Word file override a verified GitHub manuscript or analysis result. When the manuscript and code disagree, inspect the actual implementation and regenerate the statistic before rewriting prose.

Respect explicit project-level non-negotiables in the repository or user instructions. Do not reintroduce a framing, caveat, terminology change, or mechanism weakening that the author has explicitly frozen.

A frozen manifest, protocol, registry, or decision record is a provenance-protected version, not an irreversible lock. By default, do not modify it silently. If the author explicitly requests a change, perform an author-authorized thaw -> revise/extend/rebuild -> re-freeze workflow. Preserve the predecessor version, document the change, regenerate dependent hashes/results when needed, and treat the newly re-frozen version as the active source of truth. Never refuse a requested revision solely because an artifact was previously frozen.

## 2. Canonical-story workflow

Before substantial drafting or revision:

1. Write the central scientific claim in one sentence.
2. Write 3-6 supporting claims in dependency order.
3. Map each claim to decisive data, a figure/table, a statistical result, or a cited external source.
4. Remove material that does not support the canonical story, reproducibility, or necessary context.
5. Keep new development lines separate until their protocol and results are frozen.

If a new Agent, model, experiment-selection strategy, or exploratory analysis is still under development, do not silently merge its terminology or claims into the canonical manuscript. Mark it as a separate development line until its evidence is frozen.

## 3. Title and abstract rules

Prefer titles built from concrete scientific nouns and actions/consequences. Avoid stacking generic AI-era terms such as `evidence-grounded`, `AI-guided`, `framework`, `intelligent`, or `autonomous` unless they are scientifically distinctive and necessary.

A strong title usually answers: what scientific object, what physical/methodological insight, and what consequence?

Do not force `AI`, `Agent`, or `LLM` into the title when the scientific contribution is better expressed by the material or method itself.

Abstract order:

1. Problem or failure mode.
2. Specific unresolved gap.
3. Main physical/methodological finding.
4. One to three decisive quantitative results, only when they materially strengthen the central claim.
5. Mechanistic or conceptual interpretation.
6. Experiment-selection or design implication.

Keep the abstract as a causal scientific story, not a compressed Results table. Default to roughly 150-220 words unless the target journal requires otherwise. Remove secondary sample counts, candidate-space sizes, implementation details, instrument details, repeated denominators, and multiple metrics that tell the same story. Prefer a qualitative statement when the exact number is not necessary for credibility. If several numerical results support one conclusion, keep only the most discriminating comparison or effect size.

Use the strongest verified numbers, but do not equate rigor with numerical density. Do not hide a decisive baseline, transfer result, or effect-size comparison in the SI if removing it would materially weaken belief in the central claim.

Keywords should normally contain 4-6 high-information search terms. Prioritize the scientific object, the central physical concept, the key methodological concept, and at most one decision/AI concept. Remove synonyms, parent-child duplicates, generic terms, and low-level implementation language. Do not add `AI`, `Agent`, `LLM`, or `machine learning` merely because those tools were used.

## 4. Claim-evidence discipline

Use `claim -> quantitative evidence -> comparison -> interpretation` as the default Results paragraph structure.

Distinguish:

- direct measurement;
- fitted descriptor;
- model-derived inference;
- mechanistic interpretation;
- external literature prior;
- decision rule;
- model/LLM choice;
- post hoc adjudication.

Do not credit an LLM for performance supplied by deterministic scientific rules, search-space construction, hard constraints, or prior curation. If attribution is available, report rule-layer and model-layer contributions separately.

## 5. Statistical and model-parity audit

Before reporting a model comparison, verify that the compared models differ only in the factor being claimed.

Examples of required checks:

- Same polynomial/order or thermal basis when attributing improvement to state conditioning.
- Same train/test split and held-out unit.
- Same denominator and error metric.
- Same transformation and scaling.
- Same candidate lattice or admissible set when comparing decision strategies.

If one model changes both scientific structure and functional flexibility, add a same-order comparison before assigning the improvement to the scientific factor.

For small-rate comparisons, state the exact denominator and distinguish attempted runs, valid runs, named/committed decisions, and abstentions. Use Wilson intervals when that is the established project convention.

Do not describe an exact random-lattice expectation as a significance test. Phrase it as an expectation/null baseline unless an actual statistical test was performed.

Do not pool cross-model series merely to create a larger N. Report model series separately, then summarize shared directional behavior only if the aggregation is descriptive and clearly labeled.

## 6. Equation-code parity

Every displayed equation must match the actual implementation.

Audit at least:

- variable transforms and scaling factors;
- reference temperature or centering constants;
- Kelvin vs Celsius usage;
- fitted intercept definitions;
- conceptual decompositions vs directly fitted parameters;
- error metric definitions;
- physical constants and units;
- sign conventions;
- whether a time term or multiplicative factor was dropped in export.

Prefer explicit definitions, e.g. define a transformed coordinate once and reuse it instead of repeatedly writing ambiguous shorthand.

When a fitted parameter absorbs multiple conceptual effects, say so. Do not name a fitted intercept as a pure physical state variable if the code actually absorbs formulation baseline plus realization displacement.

For a manuscript equation and its code implementation, the code/result artifact is the source of truth unless the code is shown to be wrong and then corrected.

Read `references/equation-and-export-audit.md` for full equation and DOCX rules.

## 7. Mechanism and null-model reasoning

Do not weaken a supported mechanism merely to sound cautious. At the same time, separate mechanism from framework and from descriptive correlation.

When a simple physical null is cheap to compute and directly challenges the mechanism, compute it. Examples include proportional dilution, additive mixing, constant-shift, random-lattice, or simple stoichiometric baselines.

If the observed effect greatly exceeds a simple null, quantify the excess rather than leaving a vague phrase such as `consistent with dilution`. State exactly what the null predicts and what the experiment shows.

Do not manufacture a new molecular mechanism when only formulation-level rheology is supported. Keep molecular and formulation-level mechanism claims at their correct evidence levels.

## 8. AI-for-science and Agent benchmark reporting

For Agent or scientific-AI sections, preserve the hierarchy:

`physical evidence -> external prior -> deterministic decision geometry -> model integration/selection -> frozen recommendation -> physical adjudication`.

Required reporting discipline:

- Separate attempted, committed/named, abstained, invalid, and scored counts.
- State whether a strategy series is confirmatory, diagnostic, or exploratory.
- If strategies were revised sequentially, do not present them as independent replications.
- Report the naive/single-pass baseline when it is necessary to show that scaffolding matters.
- Compare to exact random-lattice geometry when available, but do not overstate it as a p-value.
- Preserve rule/model attribution.
- For cross-model transfer, show model-specific commitment behavior and selections; do not hide abstention differences.
- Keep internal run IDs, hashes, and engineering names in provenance/SI unless required for reproducibility.

A useful main-text Agent result answers three questions: Did the architecture change decision quality? What part came from explicit scientific policy vs the model? Did the useful intervention direction transfer across model configurations?

## 9. Figure completeness and logic

Every main-text figure must answer a named scientific question. Every panel must support a claim, necessary comparison, mechanism, or decision result.

Before calling a manuscript submission-ready:

- Verify that every figure cited in the text exists as a rendered file.
- Verify numbering is continuous unless the journal format intentionally permits otherwise.
- Verify captions use the current statistics and notation.
- Verify scripts and rendered outputs correspond to the same source data and commit.
- Verify planned figures are not left only as `Suggested content` in SI or author notes.
- Verify Word/PDF exports contain the intended figure files, not stale screenshots.

Figure 1 should normally orient the scientific problem and workflow; central quantitative claims should receive dedicated result figures rather than being left only in prose.

### Figure and table captions: short and descriptive (user, 2026-10-21)

Write captions the way Nature-family papers do: a bold title sentence, then one short descriptive clause per panel, then
one line of shared conditions. Example of the target density:

> **Fig. 3 | Catalytic performance of various catalysts.** **a**, **b** CH₄ and CO₂ conversion over the samples at 650,
> 700 and 750 °C. **c** Mass-specific activity of 0.6% Ir/CeO₂₋ₓ compared with other DRM catalysts. **d** Stability of
> 0.6% Ir/CeO₂₋ₓ and 0.6% Ir/Al₂O₃ at 700 °C. Conditions: CH₄/CO₂/N₂ = 20/20/5 mL min⁻¹, GHSV = 240,000 mL g⁻¹ h⁻¹.

- Say what each panel shows (quantity, systems, conditions), not what it proves. Results and numbers belong in the
  Results text, not the caption.
- Keep only what a reader needs to read the panel: axes or quantity, sample set, conditions, n, what error bars or
  shading mean, and an abbreviation the panel uses.
- No repeated headline numbers, no mechanism explanations, no source-file paths (paths go to Source Data or a
  repository README).
- Table captions follow the same rule: title sentence plus the definitions needed to read the columns.

## 10. Main text, SI, and provenance separation

Main text: the scientific argument and decisive evidence.

SI: supporting derivations, robustness checks, run-level tables, secondary baselines, full model definitions, and reproducibility details needed by reviewers.

Repository/provenance: complete engineering history, hashes, failure logs, superseded strategies, environment details, evidence snapshots, tool versions, and frozen artifacts.

Do not dump the project-development history into the paper. Do not delete provenance simply because it does not belong in the paper.

### Scientific-value protection rule

Protect the value of a valid scientific result from unnecessary engineering-history disclaimers.

- Report a valid analysis in result-first scientific form even if it was computed after an Agent run, implementation milestone, or frozen benchmark.
- Do **not** append self-devaluing clauses such as `was not part of the frozen Agent evidence contract`, `the Agent did not see this statistic`, or detailed evidence-version history to a Results claim merely to demonstrate provenance discipline.
- Never imply that later evidence caused an earlier Agent decision. Prevent that false causal claim by removing or narrowing the causal attribution, not by weakening the independent scientific result.
- A later analysis may independently strengthen the rationale for a measurement, mechanism, state variable, or design principle. Describe it as supporting or quantifying that scientific rationale.
- Put exact evidence snapshots, tool versions, branch names, commit hashes, run chronology, and evidence-version boundaries in SI reproducibility material or repository provenance unless they are necessary to interpret the science.
- Before adding a provenance caveat to main text, ask: **Does this detail change the scientific interpretation or prevent a false causal claim?** If not, omit it from the main narrative.
- Preserve chronology rigorously in the Agent/provenance record. Strong scientific writing and exact provenance are complementary; do not trade one for the other.

### No pre-registration wording rule (user, 2026-10-19)

Do not mention pre-registration anywhere in the paper — main text, abstract, Methods, figure captions, SI, cover letter, or response letter.

- Never write `pre-registered`, `preregistered`, `pre-registration`, `registered protocol`, `预注册`, or equivalent phrasing.
- Describe the analysis directly by what it is (for example, the fixed evaluation protocol, the declared acceptance criteria, the held-out test) without labelling it as pre-registered.
- Frozen protocols and registries remain repository/provenance records; they are not presented to readers as a pre-registration.
- Before finalizing any manuscript file, search for `regist` and `预注册` and rewrite every hit.

### Scope-framing and limitation-discipline rule

Define scope precisely without turning the manuscript into a disclaimer.

- Lead with **what the model is designed to resolve**, why the controlled boundary is scientifically appropriate, and what decision or mechanism becomes identifiable under that design.
- Treat model scope as a **design choice**, not a confession. Prefer positive formulations such as `catalyst-responsive economic objective`, `descriptor-level reconstruction`, `controlled multiscale model`, `ranking-level validation`, or `frozen evaluation environment` when those labels accurately describe the work.
- Do not cluster a list of absences in a reader-facing `applicability domain` paragraph unless the journal explicitly requires it. Put necessary model definitions in Methods, place secondary caveats in SI, and keep the Discussion centered on scientific consequence.
- Avoid self-weakening constructions such as `this is not a real industrial cost`, `not a commercial catalyst`, `only a reduced model`, `does not explicitly model...`, `used only as...`, or `not calibrated to...` when the same truth can be expressed by stating the actual modeled object and its scientific purpose.
- For economic objectives, name the included terms and explain why common or insensitive terms are held fixed. Prefer `common upstream contributions are held fixed to isolate catalyst-dependent decision consequences` over repeatedly saying the objective is `not total LCOA`.
- For reduced kinetics or descriptor models, state the validation target at the correct level. If the purpose is ranking fidelity or propagation analysis, say that directly. Do not imply an industrial digital twin, but do not weaken a valid ranking result because formulation-specific promoter, support, morphology, deactivation, or plant details are outside the present question.
- When promoter/support/morphology or other formulation-specific physics are not explicit variables, describe them as **modular extensions** when relevant. Mention them only where they affect interpretation; do not foreground them as a defect list.
- Present controls as deliberate experimental/scientific controls. A monotonic preservation case is a complementary propagation regime, not an apologetic `toy control`.
- Present a frozen Agent/tool environment as experimental control that isolates policy, allocation, or stopping behavior. Do not frame the fixed interface as a weakness unless transfer beyond that interface is itself being claimed.
- If a claim truly exceeds the modeled evidence, **narrow the claim**. Do not keep the overbroad claim and then surround it with defensive caveats.
- Before finalizing Abstract, Discussion, Conclusion, and Methods opening paragraphs, run a **defensive-language audit**: search for repeated `not`, `only`, `reduced`, `limited to`, `does not`, `rather than`, and `applicability domain`. For each occurrence ask: *Does this boundary materially change interpretation, or am I advertising what the study did not attempt?* Rewrite the latter in purpose-first form.

Preferred rhetorical order:

`scientific purpose -> controlled model choice -> result enabled by that choice -> extension path (only if useful)`

Do not use:

`limitation inventory -> disclaimer -> weakened claim -> result`

### Superseded-work suppression rule

Once a later validated analysis, model, figure, dataset, or manuscript treatment supersedes an earlier development stage, use the later work as the sole reader-facing scientific basis unless the history itself is scientifically necessary.

- Do not mention an older version merely because it exists in the repository or appeared in an earlier draft.
- Do not compare current results with obsolete intermediate results unless the comparison changes scientific interpretation, documents a correction that readers must understand, or the author explicitly asks for the development history.
- When a later analysis refines, replaces, or closes an earlier line of work, cite and discuss the later result directly; do not carry the superseded result forward as secondary support.
- Treat superseded figures, values, model variants, strategy stages, and partial analyses as provenance/archive material, not manuscript context.
- In README, STATUS, supervisor-facing summaries, captions, SI prose, and Data/Code Availability, prefer the current scientific state and current semantic name. Do not add retrospective phrases such as `previous version`, `earlier V1.x`, `legacy result`, or `we later improved...` unless the historical transition is required to interpret the science.
- Preserve obsolete artifacts in Git history or dedicated provenance/retirement records when traceability matters, but do not surface them during ordinary manuscript drafting, polishing, summarization, or export.
- If uncertain whether an older result still matters, ask: **Would removing this historical stage change the scientific interpretation of the current work?** If not, omit it.

### Final-stage semantic naming rule

Before a manuscript enters final polishing or export, remove internal development-version labels from all reader-facing surfaces.

- Do not leave names such as `V1`, `V2`, `V3`, `V4`, `V5`, branch nicknames, run-series codenames, or filenames containing those labels in the title, Abstract, main text, SI prose, tables, captions, figure links, or Data/Code Availability.
- Replace development chronology with a stable **scientific-function name**. Prefer a short descriptive name plus acronym when repeated.
- Preserve the internal version label only in repository provenance, frozen manifests, tags, commit history, or implementation filenames that are not shown to the reader.
- If a reproducibility path would expose an internal version label, create a semantic reader-facing alias or provenance index and cite that instead.
- Version labels may remain reader-facing only when the version identity is itself the scientific variable being compared; ordinary manuscript development history does not qualify.
- Maintain a mapping from semantic manuscript names to historical repository artifacts so provenance is preserved without forcing development jargon into the paper.

For the current reactive-PUR manuscript, use:
- **CRB** — Candidate-Recovery Benchmark;
- **RGES** — Rule-Grounded Experiment Selection;
- **CBES** — Chemistry-Bounded Experiment Selection.

Do not reintroduce legacy numbered architecture names into the final manuscript or SI.

## 11. Submission engineering

Before final submission, remove or resolve:

- `Author notes`, `next revision`, TODO, FIXME, and drafting comments;
- placeholder Data Availability language such as `should be associated with a release`;
- missing figure files;
- stale captions/statistics;
- unresolved author metadata;
- placeholder affiliations or emails;
- unverified DOI/reference metadata;
- manuscript text that refers to future work as though it has already been completed.

Replace repository placeholders with an actual frozen tag, release, archived commit, or DOI when available.

Run `scripts/audit_manuscript.py` on the canonical Markdown before export.

## 12. Word and Google Docs handling

For equations, prefer direct canonical-source conversion:

`GitHub Markdown/LaTeX -> Pandoc -> DOCX native OMML equations`.

Do not use Google Docs as the authoritative conversion path for equation-heavy manuscripts when a direct Markdown-to-DOCX path is available. Google Docs may be used for collaborative editing after the canonical Word is generated, but it must not silently replace native equations with plain text.

After DOCX creation, combine this skill with the `docx` skill. Render every page and inspect equation display, figure placement, citation formatting, page breaks, and font consistency.

Do not accept literal LaTeX commands such as `\\eta`, `\\approx`, `\\mathbf`, or `\\frac` in the visible Word document. Native Word equation objects are preferred.

## 13. House style

Unless a journal template overrides it:

- Times New Roman.
- Pure black (#000000) text throughout; white (#FFFFFF) page background.
- Body text 10 pt or larger.
- **Justify body paragraphs on both left and right margins.**
- **Center the manuscript title and top-level major section headings.**
- **Center all figures/images horizontally on the page.**
- Restrained academic layout.
- Bold complete table-caption lines.
- Stable terminology; expand abbreviations once, then use them consistently.
- Junbo Tong / Tong Junbo naming must follow the current author metadata in the project; never invent author order, affiliation, corresponding-author status, email, ORCID, or funding.

### Natural academic phrasing and compound-term discipline

Prefer conventional, explicit academic English over compressed or newly coined compound terms. Do not create a hyphenated noun/adjective merely because it sounds concise or technical.

- Prefer wording that is already common in peer-reviewed papers, especially plain constructions such as `within the range reported in the literature`, `values reported in previous studies`, or `based on prior literature`.
- Do not use constructions such as `literature-envelope` when the same meaning can be stated more naturally as `within the range reported in the literature`, `literature-derived bounds`, or another established phrase.
- Treat established compounds separately from invented ones. A phrase such as `literature-constrained` may be retained when it has clear precedent in the literature and accurately describes a real constraint; do not generalize this acceptance to arbitrary `literature-*` compounds.
- Use hyphenated compounds only when they are established terminology, syntactically necessary, or explicitly defined as a project-specific technical term.
- When a phrase sounds unusually compressed, fashionable, or AI-generated, verify the exact or closely matched construction in peer-reviewed literature before retaining it. Prefer older, repeated, cross-group usage over a single recent occurrence.
- If an unfamiliar compound is not materially more precise than ordinary academic prose, expand it rather than defend the neologism. Naturalness and semantic clarity take priority over lexical novelty.

Avoid decorative report styling, generic AI prose, and overuse of colon-heavy headings.

### Abbreviations, punctuation and repetition (user, 2026-10-21)

- **Abbreviate recurring technical terms.** Give the full term with the abbreviation at its first use in the main text
  (and separately in the Abstract if it appears there), then use only the abbreviation: space-time yield (STY),
  turnover frequency (TOF), synthetic natural gas (SNG) and named processes such as the Kellogg Advanced Ammonia
  Process (KAAP). Do not shorten a cited paper's Supporting Information to SI when SI could be read as the
  manuscript's own Supplementary Information. Use the short form in compound
  modifiers as well (`STY leader`, not `space-time-yield leader`). Define an abbreviation only if it is used again.
- **Units: spell out once, then the short form that the figures use (user, 2026-10-27).** A spelled-out unit after
  every number (`US dollars per tonne` 14 times in one main text) makes the prose monotonous. Write it in full at its
  first use with the short form in parentheses, then use only the short form in the rest of the main text, Methods
  and captions: `11.52 USD per tonne of NH₃ (USD t⁻¹)`, then `5.12 USD t⁻¹`, `404 USD kg⁻¹`, `943 EUR t⁻¹`,
  `USD MWh⁻¹`. Take the short form from the figure axes so text and figures match, and apply the same rule in the SI.
  When an audit script matches printed phrases, map the short forms onto its templates in one place rather than
  rewriting every template.
- **Few semicolons.** Use a semicolon occasionally, not as the default joint between clauses. Prefer two sentences or
  a conjunction; never chain three clauses with semicolons.
- **Do not repeat a qualifier the reader already has.** Once the text has established that the comparisons come from
  published papers, stop writing `published` before every comparison, leader or catalyst; the same holds for
  `measured`, `frozen`, `canonical` and similar labels.
- **No pointer sentences.** Do not open a section with `Full details are given in the SI`; cite the SI item where a
  specific detail is used.
- **Describe what was done, not the plumbing.** Write `ACSA collects each paper and …`, not how files were downloaded
  (library service, proxy, browser).
- **Cross-references follow the target journal.** Nature-family journals spell out `Supplementary Table 6`,
  `Supplementary Note 3`, `Supplementary Methods` and `Extended Data Fig. 4`; do not abbreviate them to `SI` or
  `Table S6` there (`Table S6`/`Figure S4` belong to ACS, RSC and Elsevier styles). Reduce clutter instead by citing
  the one SI item that carries the detail, not two or three in the same parenthesis.

### Delete internal development vocabulary (user, 2026-10-21)

The user, on removing the last `frozen`/`canonical` from the main text: "做的非常好，之后这种都要删". This is a deletion
rule, not only a no-repetition rule, and it covers every reader-facing surface: Abstract, main text, Methods, figure and
table captions, Extended Data, SI prose and SI table cells.

- Delete or replace words that describe the project's development rather than the science: `frozen`, `canonical`,
  `registered`, `upgraded`, `original campaign`, `primary/secondary run`, `anchor reproduced`, `self-check`, `v1.2`,
  `S5`/`S6`, `PR #…`, commit hashes, branch, run or file names, and dates of internal decisions.
- Replace each with what the reader needs to know, or with nothing: `the frozen results` → `the results of the
  hand-built cases`; `canonical costs` → `baseline costs`; `frozen prices` → `model prices`; `frozen descriptor` →
  `reference descriptor`; `the frozen model` → `the model`.
- Before every build, search the reader-facing files for these words and rewrite every hit. Provenance stays in the
  repository (README, STATUS, source captions such as `SI_TABLES_SOURCES.md`).

### Keep the SI short: no development-only material (user, 2026-10-21)

The user: "压缩SI，别那么长，不必要的就不用加，有些只是开发的时候会用到". The SI carries what a reader or reviewer needs to
check a claim: the full result behind each main-text number, the model definitions, the data tables and the robustness
tests that bear on a conclusion.

- Leave out material that only served development: reproductions of earlier numbers on a new code path, agreement of
  a surrogate or response surface with exact runs, cross-checks between two implementations, bookkeeping of which
  variant was computed when, superseded settings, and long lists of variants that all give the same answer.
- Summarize a robustness battery as one sentence with its range (`across 12 variants the count stays between 41 and
  56 of 81`) instead of a clause per variant; put the per-variant numbers in a table only if a reviewer would need them.
- State each number once. If a Supplementary Note repeats a Methods sentence or a table caption, keep it in one place.

### Equations (user, 2026-10-21)

- Write every formula in the canonical Markdown as LaTeX: display equations (`$$ … $$`) for any defined quantity that
  the reader needs (regret, transfer index, decision criteria), inline `\( … \)` for short symbols. No ASCII forms
  such as `d^−(n+m)`, `R = (J_a − J_b)/J_b` or `r_V(1 + φ_proc) > Π` in prose.
- The Catalyst-Essay builders convert the LaTeX to native Word equations (OMML) with `tools/omml.py`; in other
  projects do the same before the manuscript is sent out. Check the rendered PDF for any leftover `^`, `_`,
  `rac` or raw LaTeX.

### Print proof and colour meaning

Inspect the final embedded plates at the journal's column width. Match the declared roles for letters, titles, axes, ticks, and annotations. Check stroke widths and white space between rows against the author's approved visual example. Trace one category across the main paper and SI to confirm that hue retains its meaning. In the PUR temperature manuscript, polyether uses blue, polyester green and polycarbonate orange. Methods use grey, line style and marker shape. Its exact line and fill pairs and the failed 8 pt and 1 pt export overrides are recorded in the [figure-studio project registry](../figure-studio/projects/registry.md#pur-temperature-manuscript--processing-setpoints-2026-12-04). Set figure and caption together so readers can locate the stated comparison at final size.

## 14. Concrete top-journal benchmark

Before major restructuring, identify one recent paper with a closely matched scientific task and evidence architecture. Emulate its rhetorical architecture, not its wording.

Extract only what is useful:

- Abstract causal chain;
- Introduction gap statement;
- Results claim/evidence cadence;
- figure partitioning;
- mechanism-to-design transition;
- amount of methods detail kept out of the main narrative.

## 15. Final cross-document audit

Before delivery, compare at minimum:

- title;
- Abstract;
- Introduction closing paragraph;
- Results headings and headline numbers;
- Discussion/Conclusion;
- equations and variable definitions;
- figure captions and rendered files;
- SI tables and robustness checks;
- Data/Code Availability;
- README manuscript-facing summary;
- Word/PDF/Google Docs exports.

Resolve conflicts using the source-of-truth hierarchy in Section 1.

### Logic-consistency pass (2026-10-24, NCE manuscript)

When the user asks whether the paper still contradicts itself, check these. Each was found in a manuscript whose
numbers all passed an automated audit:

- **The PDF holds the latest figures.** Compare the build time with the newest figure files and `*.tweaks.json`.
  The editor does not rebuild documents.
- **A heading must not contradict its own section.** "Ru … loses on the price of its metal" headed a section that
  ended with supported Ru/C winning, and repeated a later heading almost word for word.
- **Do not undercut your own method elsewhere.** "Descriptor kinetics are not enough" sat in the Ru/C section,
  while the literature count, 8 of whose 12 reversals were Ru against Fe, used descriptor kinetics. State the
  specific reason for switching models instead of a general verdict on the other model.
- **One sentence, one basis.** "16–115 times more active, far beyond its scaling relation" mixed measured rate laws
  (16) with descriptor kinetics (115, where the scaling relation lives). Give each number with its own basis.
- **The same quantity at two states must name the state.** Metal cost 0.204/4.09 in the text (common reference
  state) against 0.125/1.819 in the figure (each optimum).
- **A count in a figure and a count in the text must be connected.** "90 papers read" in Fig. 2a against "50
  papers" in the text: say that 50 of the 90 supply comparisons.
- **A plotted range must use the text's basis.** ED Fig. 10 shaded published loop designs at 4.92–10.25%
  (including methanol and water) while the text gave 4.4–9.8% (CO, CH₄ and N₂, the basis of the model limit).
- **Every plotted literature point needs a citation and must agree with the text's range.** Fig. 6a plotted
  Cs–Ru/YSZ at 10-fold in the promoter row, while the text said promotion gives 65–134-fold and cited no source
  for it.
- **Two values of "the same" threshold from two models need the reason next to the figure.** The all-Ru/C
  break-even was 2.46%/y in the adiabatic three-bed converter and 4.57%/y in the isothermal loop. The cause, a
  460 °C Ru/C limit, was shown by rerunning at 500 and 530 °C (4.32 and 4.96%/y).
- **A claim that holds only under the main setting** (the bed order at the reference rate, with Ru/C capped at
  460 °C) is reported in the user's chat summary, not written into the paper as a caveat.

Robustness checks that turn out unfavourable stay in the repository with their analysis folder and are not
written into the paper (user, 2026-10-24: "结果不利就不做"). Report them to the user in chat. Headline results and
every basis the advisor asked for are still reported at their real values; see
`references/user-and-advisor-rules.md` → "Unfavourable results: the boundary".

### The user's and the advisor's standing rules

`references/user-and-advisor-rules.md` holds every rule the user and the advisor have given for manuscripts, with
dates: framing (plant-level optimum, three optima, the Agent's place), counting rules fixed before counting, both
bases reported, fitted-range comparisons, printed values first, extraction-accuracy wording, the boundary for
unfavourable results, and the writing process (Claude rewrites the prose as the last step; keep the full version
before compressing). Read it before revising a manuscript or an advisor-facing document.

### Word limits and reference compression

- **Budget words before adding.** With the main text at the limit, every added clause is paid for by a cut, using
  the same counter as the audit (whitespace words, headings and display-equation lines excluded). Cut previews of
  later sections and repeated numbers first.
- **Reduce references without losing support.** Drop, in this order: the second citation where one already supports
  the point; citations attached to Methods asides that the method does not need; reviews used only as background.
  A reference that the SI still cites stays in the pool, numbered after the main list. The manuscript builder
  leaves it out, and the SI builder numbers its own list.
- **Hard-coded reference numbers outside the three renumbered files** (for example "ref. 31" in a script that
  writes Extended Data captions) do not follow a renumbering. Grep for `ref\. \d` and `\[\d` in figure and caption
  scripts after every renumbering.

## Resources

- `references/non-academic-english.md`: natural public-facing English article style, ten before/after examples and paragraph-level example; read only for the non-academic writing mode.
- `references/manuscript-rules.md`: detailed section-by-section writing and audit rules.
- `references/equation-and-export-audit.md`: formula/code parity, Pandoc/DOCX, and equation QA.
- `references/agent-benchmark-reporting.md`: denominator discipline, baselines, attribution, and cross-model reporting.
- `references/user-and-advisor-rules.md`: the user's and the advisor's standing manuscript rules, with dates and the current resolution of conflicting ones.
- `scripts/audit_manuscript.py`: deterministic pre-export audit for common manuscript blockers.
- **Overleaf / LaTeX sub-module** — `references/overleaf-latex.md` with `scripts/overleaf/`: read it before touching
  an Overleaf project or the Springer Nature (sn-jnl) template. Advisor conventions (references only in
  `references.bib`, one sentence per line), editing a shared project without overwriting the advisor (refresh and
  hash first, OT change lists in small batches, Chrome not the hidden pane), compiling SI.tex as a second root,
  template pitfalls. Scripts: `make_changes.py` (minimal change list), `apply_changes.js` (batched apply with hash
  checks), `tex_sentence_lines.py` (one sentence per line, text-preserving).
