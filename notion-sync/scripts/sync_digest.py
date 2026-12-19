"""Build the content of a project status sync (Notion page, Tencent Docs Gist, daily summary) from local records.

Collects, since the last sync:
- git: branch, HEAD, commits, files changed per top-level folder, open PRs (gh);
- PROJECT_STATE.md: dated sections newer than the last sync, plus the pending/next-step sections;
- manuscript: page count of a PDF, word and CJK-character count of a DOCX.

Prints Markdown on stdout; the agent pastes it into one notion-create-pages call (and a short root callout).

Usage:
  cfpy sync_digest.py <project root> [--repo DIR] [--since YYYY-MM-DD] [--doc FILE ...] [--max-lines 25] [--mark]
  --mark records today as the last sync in <root>/.sync_state.json after printing.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
from pathlib import Path

PENDING = re.compile(r"待办|下一步|待决|待定|阻塞|Next|Pending|Blocker|TODO", re.I)
DATE = re.compile(r"(20\d\d)-(\d\d)-(\d\d)")


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip()


def find_repo(root, explicit):
    """The checkout whose HEAD is newest among the repository's worktrees (work often lives in a worktree)."""
    if explicit:
        return Path(explicit)
    base = root if (root / ".git").exists() else next((p.parent for p in root.glob("*/.git")), None)
    if base is None:
        return None
    trees = [Path(l[9:]) for l in git(base, "worktree", "list", "--porcelain").splitlines() if l.startswith("worktree ")]
    return max((t for t in trees if t.exists()), key=lambda t: int(git(t, "log", "-1", "--format=%ct") or 0),
               default=None)


def github_slug(remote):
    """Keep only a GitHub owner/repository pair in the digest and CLI arguments."""
    match = re.fullmatch(
        r"(?:git@github\.com:|(?:https?|ssh)://(?:[^/@]+@)?github\.com(?::\d+)?/)"
        r"([a-z0-9-]+/[a-z0-9_.-]+)/?(?:[?#].*)?", remote, re.I)
    return match[1].removesuffix(".git") if match else ""


def open_prs(slug):
    # Fetch one extra to distinguish a complete page from a truncated list.
    try:
        result = subprocess.run(
            ["gh", "pr", "list", "--repo", slug, "--state", "open", "--limit", "11",
             "--json", "number,title,headRefName,url"],
            check=True, capture_output=True, text=True, encoding="utf-8", timeout=20)
        rows = json.loads(result.stdout)
        if not isinstance(rows, list):
            raise ValueError("unexpected PR listing")
        count = str(len(rows)) if len(rows) <= 10 else "至少 11"
        lines = [f"- 未合并 PR {count} 个"]
        for pr in rows[:10]:
            lines.append(f"  - [#{pr['number']} {pr['title']}]({pr['url']})（`{pr['headRefName']}`）")
        return lines
    except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError):
        return ["- 未合并 PR 数量待核实，GitHub CLI 未返回可用列表"]


def git_section(repo, since):
    out = []
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    head = git(repo, "log", "-1", "--format=%h %cs %s")
    remote = git(repo, "remote", "get-url", "origin")
    slug = github_slug(remote)
    web = f"https://github.com/{slug}" if slug else ""
    out.append(f"- 仓库：`{repo}`" + (f"（{web}）" if web else ""))
    out.append(f"- 分支 `{branch}`，HEAD `{head}`")
    log = git(repo, "log", f"--since={since} 00:00", "--no-merges", "--format=%h %cs %s")
    commits = [l for l in log.splitlines() if l]
    out.append(f"- {since} 以来提交 {len(commits)} 个")
    for c in commits[:30]:
        out.append(f"  - `{c[:7]}` {c[8:]}")
    if len(commits) > 30:
        out.append(f"  - ……另有 {len(commits) - 30} 个")
    first = git(repo, "rev-list", "-1", f"--before={since} 00:00", "HEAD")
    if first:
        per_dir = {}
        for line in git(repo, "diff", "--numstat", first, "HEAD").splitlines():
            add, rem, path = line.split("\t", 2)
            top = path.split("/", 1)[0] if "/" in path else "(根目录)"
            n = per_dir.setdefault(top, [0, 0])
            n[0] += 1
            n[1] += 0 if add == "-" else int(add) + int(rem)
        if per_dir:
            out.append("- 改动文件（按顶层目录：文件数 / 行数）：" + "，".join(
                f"`{k}` {v[0]}/{v[1]}" for k, v in sorted(per_dir.items(), key=lambda kv: -kv[1][1])[:10]))
    if slug:
        out.extend(open_prs(slug))
    return out


def state_section(root, since, max_lines):
    f = root / "PROJECT_STATE.md"
    if not f.exists():
        return []
    sections, cur = [], None
    for line in f.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            cur = [line[3:].strip(), []]
            sections.append(cur)
        elif cur:
            cur[1].append(line)
    keep_new, keep_pending = [], []
    for title, body in sections:
        dates = ["-".join(m) for m in DATE.findall(title)]
        if dates and max(dates) >= since:
            keep_new.append((title, body))
        elif not dates and PENDING.search(title):
            keep_pending.append((title, body))
    out = []
    for label, group in (("新进展（PROJECT_STATE）", keep_new), ("待办与待决（PROJECT_STATE）", keep_pending)):
        if not group:
            continue
        out.append(f"\n## {label}")
        for title, body in group:
            text = [l for l in body if l.strip()]
            out.append(f"\n### {title}")
            out.extend(text[:max_lines])
            if len(text) > max_lines:
                out.append(f"……（共 {len(text)} 行，见 `{f}`）")
    return out


def doc_section(docs):
    out = []
    for d in map(Path, docs):
        if d.suffix.lower() == ".pdf":
            import pypdfium2
            out.append(f"- `{d.name}`：{len(pypdfium2.PdfDocument(str(d)))} 页，{d.stat().st_size / 2**20:.1f} MB")
        elif d.suffix.lower() == ".docx":
            import docx
            text = "\n".join(p.text for p in docx.Document(str(d)).paragraphs)
            cjk = len(re.findall(r"[一-鿿]", text))
            words = len(re.findall(r"[A-Za-z][A-Za-z'-]*", text))
            out.append(f"- `{d.name}`：英文 {words} 词，中文 {cjk} 字，{d.stat().st_size / 2**20:.1f} MB")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--repo")
    ap.add_argument("--since")
    ap.add_argument("--doc", nargs="*", default=[])
    ap.add_argument("--max-lines", type=int, default=25)
    ap.add_argument("--mark", action="store_true")
    a = ap.parse_args()

    root = Path(a.root).resolve()
    state_file = root / ".sync_state.json"
    last = json.loads(state_file.read_text(encoding="utf-8")).get("last_sync") if state_file.exists() else None
    since = a.since or last or (dt.date.today() - dt.timedelta(days=7)).isoformat()
    today = dt.date.today().isoformat()

    lines = [f"# {root.name} 进展同步 {today}", f"\n> 范围：{since} → {today}（上次同步：{last or '无记录'}）", "\n## 仓库"]
    repo = find_repo(root, a.repo)
    lines += git_section(repo, since) if repo else ["- 没有找到 git 仓库"]
    if a.doc:
        lines += ["\n## 稿件"] + doc_section(a.doc)
    lines += state_section(root, since, a.max_lines)
    print("\n".join(lines))

    if a.mark:
        state_file.write_text(json.dumps({"last_sync": today}, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
