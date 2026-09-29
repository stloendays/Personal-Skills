#!/usr/bin/env python3
"""Inspect a local Git/C++ tool repository before development starts."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


def run(repo: Path, *args: str) -> str | None:
    try:
        p = subprocess.run(
            ["git", "-C", str(repo), *args],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
        )
        return p.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def exists(repo: Path, rel: str) -> bool:
    return (repo / rel).exists()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--human", action="store_true")
    args = ap.parse_args()
    repo = Path(args.repo).resolve()

    top = run(repo, "rev-parse", "--show-toplevel")
    if not top:
        print(json.dumps({"error": "not a git repository", "path": str(repo)}, indent=2))
        return 2
    repo = Path(top)

    version = None
    vf = repo / "VERSION"
    if vf.is_file():
        version = vf.read_text(encoding="utf-8", errors="replace").strip()

    result = {
        "repo": str(repo),
        "branch": run(repo, "branch", "--show-current"),
        "head": run(repo, "rev-parse", "HEAD"),
        "origin": run(repo, "remote", "get-url", "origin"),
        "status_porcelain": (run(repo, "status", "--porcelain") or "").splitlines(),
        "upstream": run(repo, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"),
        "version": version,
        "governance": {
            "AGENTS.md": exists(repo, "AGENTS.md"),
            "CONTRIBUTING.md": exists(repo, "CONTRIBUTING.md"),
            "CLAUDE.md": exists(repo, "CLAUDE.md"),
        },
        "build": {
            "CMakeLists.txt": exists(repo, "CMakeLists.txt"),
            "cpp/CMakeLists.txt": exists(repo, "cpp/CMakeLists.txt"),
            "vcpkg.json": exists(repo, "vcpkg.json") or exists(repo, "cpp/vcpkg.json"),
            "conanfile": exists(repo, "conanfile.py") or exists(repo, "conanfile.txt"),
        },
        "ci": {
            "github_actions": exists(repo, ".github/workflows"),
            "pr_template": exists(repo, ".github/pull_request_template.md"),
        },
    }

    if args.human:
        print(f"repo: {result['repo']}")
        print(f"branch: {result['branch']}")
        print(f"head: {result['head']}")
        print(f"origin: {result['origin']}")
        print(f"version: {result['version']}")
        print(f"dirty entries: {len(result['status_porcelain'])}")
        print("governance:", ", ".join(k for k, v in result["governance"].items() if v) or "none")
        print("build:", ", ".join(k for k, v in result["build"].items() if v) or "none")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
