This is an automatic takeover for {{campaign}}. Reply in Chinese.
Read the campaign protocol {{protocol}}, the current report and state in
{{local_folder}}, and the campaign configuration before acting.
Remote campaign directory: {{remote_folder}}.

ATTENTION items (verbatim):
{{ATTN}}

Re-check live qstat, job history, OSZICAR, OUTCAR and submission records first.
Do not qsub/qdel while monitor/lock exists or the same calculation is queued.
Stand down if a person or another agent touched the job in the last 30 minutes.
Use only reversible actions explicitly permitted by the campaign protocol and
its configured resume limits. PAUSE means report only. Never change physics,
atomic positions, fixed layers, scientific acceptance gates or the research plan.
Do not delete outputs. Preserve inputs and outputs under new continuation names.
Never handle credentials. If allocation refresh through the authorized helper
fails, request the user's allocation login; do not read the helper or its output.
Verify every submitted job using qstat, then update remote state.json counters
and job IDs, remote submission log and local monitor_actions.md consistently.
Reset only counters whose underlying problem was actually fixed.
For off-protocol or repeatedly failing problems consult Fable if available;
otherwise diagnose yourself and state that it was unavailable.

First output line: a one-sentence conclusion, at most 40 Chinese characters.
Then give a table of calculation, PBS ID, evidence, action and new job ID.
End with whether the next deterministic monitor round can proceed or a precise
decision required from the user. Do not publish or commit anything.
