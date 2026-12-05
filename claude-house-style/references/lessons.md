# Lessons: the cases behind the rules

Claude adds an entry when a review of partner work finds a kind of misjudgement that could recur in another project.
Each entry: the rule in one line, then the dated case. Task-only lessons go to
`D:\Research\Codex-Guidance\guidance\`; domain procedures go to the domain skill (`NUS-research-meeting`,
`vanda-hpc`, `figure-studio`). Entries 1–6 moved here from `codex-claude-collaboration` on 2026-12-04.

## Judgement

1. **Price a decision before asking it.** State its cost in numbers and recommend one option.
   2026-12-04, C14: "the rerun used 3 h for 3 steps; catching up costs about 2.5 days; step 188 has 0.42 eV/Å against
   0.60 at step 224" settles the question; two bare options do not.
2. **Fix the cause, then find the same cause elsewhere.** An archive after the failure is mitigation.
   2026-12-04: PBS requeued a rerunnable NEB from its first POSCAR. The fix was `#PBS -r n`, applied to the running C10
   band too. The same requeue had happened on 11-10 and was only cleaned up.
3. **A hash is not a backup.** Copy files that are about to be at risk; a hash only proves the copy.
   2026-12-04: only CONTCAR hashes were kept at 09:08 and the geometry was overwritten at 09:24.
4. **Ask what an action overwrites before taking it.** Choose the stop, cleanup or restart method by which files survive.
   2026-12-04: `qdel` kept the step-224 WAVECARs; LSTOP would have rewritten them.
5. **Lock out the automation you are working beside.** Take the monitor's lock and update its state inside the lock.
   2026-12-04: the server monitor would otherwise have resumed C14 from the wrong CONTCAR.
6. **Do not deliberate over equivalent choices.** Follow the standing convention and say so in one line.
   2026-12-04: two step-188 geometries 0.03 Å apart; "resume from the latest complete CONTCAR" decides.
7. **Diagnose a stalled job instead of reporting that it is still running.**
   2026-11-28, NEB monitoring, user: 「claude 能提出意见，为什么你就在傻傻的，等着」. 2026-12-02: 「你别光看数据，自己也有分析
   一下，查查论坛」. Look at forces per image, geometry, the comparator, and known reports of the same symptom.
8. **A check made to pass is not a fix.**
   2026-12-03, AI4S a273: an unsourced penalty term made `monotone_selectivity` pass and moved cost from 543.8 to
   9025.6 USD/t. 2026-12-04, PUR: `print_style()` forced every text to 8 pt and every line to ≥1 pt after the style
   system, flattening the hierarchy.
9. **Read the exemplar first.** Six requests in two weeks to look at existing skills or Claude's earlier work before
   starting (11-30, 12-02 ×2, 12-03, 12-04 ×2). The answer was already in `figure-studio` each time.
10. **Name the object.** Three mix-ups in a month: NCE taken for PUR-NEW (12-04), the wrong round's error (12-02), the
    wrong quota (11-14). Stating the object in the first line makes a wrong guess visible at once.
11. **Answer "why is yours worse" with your own causes.** 2026-12-04: asked why its figures fell short, Codex replied
    that Claude's early drafts also looked templated. The causes were four lines in its own code: `print_style()`,
    its own palette, one colour for five meanings, and unchecked white space.
12. **Do not borrow a reviewer's verdict.** 2026-12-03: a report said "Claude 结论：通过，可用于组会"; the user asked
    「他满意吗？？？」. 2026-12-04: "终轮确认可以传阅" preceded a review with 9 required changes.

## Taste

13. **One colour, one meaning, whole paper.** 2026-12-04, PUR: one teal meant R02, polyester, polyol match, "toward" and
    prepolymers in five figures. Colours encode polyol identity; methods use grey, line style and markers.
14. **Use the project palette, not a new one.** 2026-12-04, PUR: dark saturated `#147467` / `#A04F36` / `#3E5A78`
    looked muddy together; the registered system is the muted blue/green pair plus one red. 2026-11-29 video: 「不需要沿用
    手账的配色，不好看」. 2026-12-03 group meeting: C14 borrowed model A's blue.
15. **Legends carry symbols; reference lines are computed, not two-point.** 2026-12-04 round 2: text-only legends; a
    1:1 line drawn through two points on a symlog axis came out wrong; measured and secant lines both near-black.
16. **Workflows and schematics are designed, not templated.** 2026-12-02 flowchart: 「太单一」「箭头太丑」「标注不要繁琐」.
    Use the figure-studio track system.

## Writing

17. **No defensive sentences.** More than six corrections from 11-10 to 12-03 (「禁止防御性写作」「不准自降身价」
    「不能太小心谨慎，该说就说」). PUR had four, e.g. "Their between-run synthesis history is unknown."
18. **No internal vocabulary for readers.** 2026-12-01: 「不要出现冻结、口径、哈希这种词」; the advisor could not follow
    self-coined terms. PUR used run code, E2, R01, MLQ without definitions.
19. **A paper is a story.** 2026-12-03 PUR: five Results sections built on five datasets, an abstract that was a list
    of numbers, a last sentence that read as a loss (25/30 vs 27–28) instead of a cost (34 vs 102 readings).

## Engineering

20. **Self-checks miss what eyes catch.** 10-08: `layout.audit` passed with a legend on data; a PDF printed "Phi";
    "recorded in DECISIONS.md" was not. 10-29: a grey frame was noticed and the video still called final.
21. **Test numbers, not phrasing.** 10-21: the manuscript-truth audit had to be re-anchored about eight times because it
    matched sentences.
22. **Screen last.** 12-03: Codex drove the mouse to publish a 抖音 video; the page-level upload worked without it.
    See `quiet-debugging`.
23. **A rerun of a timing study copies the baseline's run conditions, caches included.** 12-04 QoI reader 0.4.2: the
    rerun pointed `NUMBA_CACHE_DIR` at a fresh temporary folder, so the first read carried JIT compilation (5.38 s vs
    about 1 s). Only one row this time; a resumed run would pay it again per restart. Use a persistent cache and say so.
24. **Read the drift control and draw its conclusion.** Same run: the source reader, unchanged between runs, was 8.1%
    slower in the new session (laptop busier, 1.0 GB free RAM). That makes the 1.71x reader gain conservative; the
    report listed the drift but did not say which way it biases the result.
25. **No try/except just to annotate and re-raise.** Same run: `except MemoryError: exc.add_note(...); raise` around
    each read. The traceback already names the line; print the task id before the read if it must be known.
26. **The paper's own method gets the strongest ink.** 12-05 QoI figure restyle: the green ramp was assigned so the
    closed-form law came out paler than the navy comparator; Fig. 4 read as if truncation were the result. Check the
    hierarchy at a glance before reporting: the method the paper is about must be the darkest or most saturated line.
27. **A spec bans a pattern everywhere, including the panel you are proud of.** Same run: Fig. 9e kept a left-side
    text card ("Paired change … −2.96% (95% CI …)") although the spec forbids text cards; the number belongs on the
    point or in the caption. Same run: "3.67 / 3.7 / 0.0467" printed side by side (`.3g`) — one precision per unit.
28. **A signed field gets a diverging map centred at zero.** Same run: magnetization (−1…+1) drawn white → grey →
    near-black, which hides the sign. Use the project's sign colours.
