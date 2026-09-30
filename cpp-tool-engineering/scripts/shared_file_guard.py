#!/usr/bin/env python3
"""Classify changed files relative to a Git base into contract/shared/private tiers."""
from __future__ import annotations

import argparse
import fnmatch
import json
import subprocess
from pathlib import Path

TIER0 = [
    "**/*schema*.json",
    "**/*protocol*.md",
    "**/*PROTOCOL*.md",
    "VERSION",
    "include/*.h",
    "include/*.hpp",
    "include/**/*.h",
    "include/**/*.hpp",
]
TIER1 = [
    "README.md",
    "CMakeLists.txt",
    "**/CMakeLists.txt",
    "**/main.cpp",
    ".github/workflows/*",
    ".github/workflows/**/*",
]


def git(repo: Path, *args: str) -> str:
    p = subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return p.stdout.strip()


def matches(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, p) for p in patterns)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base", default="main")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--fail-on-contract", action="store_true")
    args = ap.parse_args()
    repo = Path(args.repo).resolve()

    try:
        changed = git(repo, "diff", "--name-only", f"{args.base}...{args.head}").splitlines()
    except (OSError, subprocess.CalledProcessError) as e:
        print(json.dumps({"error": str(e), "base": args.base, "head": args.head}, indent=2))
        return 2

    tier0, tier1, private = [], [], []
    for path in [x for x in changed if x]:
        if matches(path, TIER0):
            tier0.append(path)
        elif matches(path, TIER1):
            tier1.append(path)
        else:
            private.append(path)

    report = {
        "base": args.base,
        "head": args.head,
        "tier0_contract": tier0,
        "tier1_shared": tier1,
        "tier2_private_or_other": private,
        "requires_contract_review": bool(tier0),
        "requires_shared_file_reconciliation": bool(tier1),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.fail_on_contract and tier0:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
