#!/usr/bin/env python3
"""Sum actual PBS resources_used.cput records from qstat -xf text.

When job identifiers are present, repeated snapshots of the same job are
deduplicated and the last recorded CPU time is used.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def parse_duration(value: str) -> int:
    parts = [int(part) for part in value.split(":")]
    if len(parts) != 3:
        raise ValueError(f"expected HH:MM:SS, got {value!r}")
    hours, minutes, seconds = parts
    if minutes >= 60 or seconds >= 60:
        raise ValueError(f"invalid duration {value!r}")
    return hours * 3600 + minutes * 60 + seconds


def format_duration(seconds: int) -> str:
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def read_inputs(paths: list[Path]) -> str:
    if not paths:
        return sys.stdin.read()
    return "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in paths)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path, help="Captured qstat -xf text; stdin when omitted")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    text = read_inputs(args.files)
    jobs: dict[str, str] = {}
    current_job: str | None = None
    anonymous = 0
    for line in text.splitlines():
        job_match = re.match(r"\s*Job Id:\s*(\S+)", line, re.I)
        if not job_match:
            job_match = re.match(r"\s*JOB=(\S+)", line, re.I)
        if job_match:
            current_job = job_match.group(1)
            continue
        cpu_match = re.search(
            r"resources_used\.cput\s*=\s*([0-9]+:[0-9]{2}:[0-9]{2})", line
        )
        if cpu_match:
            if current_job is None:
                anonymous += 1
                key = f"anonymous-{anonymous}"
            else:
                key = current_job
            jobs[key] = cpu_match.group(1)

    if not jobs:
        print("No resources_used.cput records found", file=sys.stderr)
        return 1
    seconds = [parse_duration(value) for value in jobs.values()]
    result = {
        "job_count": len(jobs),
        "jobs": jobs,
        "total_seconds": sum(seconds),
        "total_cput": format_duration(sum(seconds)),
        "total_core_hours": sum(seconds) / 3600.0,
    }
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"jobs: {result['job_count']}")
        for job, value in result["jobs"].items():
            print(f"  {job}: {value}")
        print(f"total_cput: {result['total_cput']}")
        print(f"total_core_hours: {result['total_core_hours']:.6f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
