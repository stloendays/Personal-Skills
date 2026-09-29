#!/usr/bin/env python3
"""Validate local release invariants for a Git/C++ product repository."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

SEMVER_RE = re.compile(r"^(?:v)?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")


def git(repo: Path, *args: str) -> tuple[bool, str]:
    try:
        p = subprocess.run(
            ["git", "-C", str(repo), *args],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
        )
        return True, p.stdout.strip()
    except (OSError, subprocess.CalledProcessError) as e:
        stderr = getattr(e, "stderr", "") or ""
        return False, stderr.strip() or str(e)


def normalize_version(value: str) -> str:
    value = value.strip()
    return value[1:] if value.startswith("v") else value


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--canonical", default="main", help="canonical release branch/ref")
    ap.add_argument("--tag", help="intended or existing release tag, e.g. v1.2.3")
    ap.add_argument("--version-file", default="VERSION")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args()

    repo = Path(args.repo).resolve()
    ok, top = git(repo, "rev-parse", "--show-toplevel")
    if not ok:
        print(json.dumps({"ok": False, "errors": ["not a git repository"], "path": str(repo)}, indent=2))
        return 2
    repo = Path(top)

    errors: list[str] = []
    warnings: list[str] = []

    version_path = repo / args.version_file
    version = version_path.read_text(encoding="utf-8", errors="replace").strip() if version_path.is_file() else ""
    if not version:
        errors.append(f"missing or empty version source: {args.version_file}")
    elif not SEMVER_RE.match(version):
        errors.append(f"version is not valid SemVer: {version}")

    _, branch = git(repo, "branch", "--show-current")
    _, head = git(repo, "rev-parse", "HEAD")
    _, status = git(repo, "status", "--porcelain")
    dirty = bool(status.strip())
    if dirty and not args.allow_dirty:
        errors.append("working tree is dirty")

    canonical_ref = args.canonical
    can_ok, canonical_sha = git(repo, "rev-parse", canonical_ref)
    if not can_ok:
        remote_ref = f"origin/{args.canonical}"
        can_ok, canonical_sha = git(repo, "rev-parse", remote_ref)
        if can_ok:
            canonical_ref = remote_ref
    if not can_ok:
        errors.append(f"canonical branch/ref not found locally: {args.canonical}")
        canonical_sha = ""
    elif head:
        anc_ok, _ = git(repo, "merge-base", "--is-ancestor", head, canonical_ref)
        if not anc_ok:
            errors.append(f"HEAD {head[:12]} is not contained in canonical ref {canonical_ref}")

    tag_commit = ""
    if args.tag:
        if not SEMVER_RE.match(args.tag):
            errors.append(f"tag is not SemVer-like: {args.tag}")
        if version and normalize_version(args.tag) != normalize_version(version):
            errors.append(f"tag/version mismatch: tag={args.tag}, {args.version_file}={version}")
        tag_ok, tag_commit = git(repo, "rev-list", "-n", "1", args.tag)
        if tag_ok and tag_commit and canonical_ref:
            anc_ok, _ = git(repo, "merge-base", "--is-ancestor", tag_commit, canonical_ref)
            if not anc_ok:
                errors.append(f"tag {args.tag} is not contained in canonical ref {canonical_ref}")
        elif not tag_ok:
            warnings.append(f"tag does not exist locally yet: {args.tag}")

    result = {
        "ok": not errors,
        "repo": str(repo),
        "branch": branch,
        "head": head,
        "dirty": dirty,
        "version_file": args.version_file,
        "version": version,
        "canonical_ref": canonical_ref,
        "canonical_sha": canonical_sha,
        "tag": args.tag,
        "tag_commit": tag_commit,
        "errors": errors,
        "warnings": warnings,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 3


if __name__ == "__main__":
    raise SystemExit(main())
