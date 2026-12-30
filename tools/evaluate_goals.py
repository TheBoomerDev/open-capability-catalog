#!/usr/bin/env python3
"""Reproduce the checked-in goal benchmark for evolve's defer policy."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import evolve  # noqa: E402


def measure(jobs: list[tuple[str, list[str]]]) -> dict[str, int]:
    result = Counter()
    for query, expected_prefixes in jobs:
        candidates, decided_alone, _ = evolve.slate(query, set(), {})
        hits = [
            any(candidate["id"].startswith(prefix) for prefix in expected_prefixes)
            for candidate in candidates
        ]
        result["jobs"] += 1
        result["decided_alone"] += int(decided_alone)
        result["decided_alone_correct"] += int(bool(decided_alone and hits and hits[0]))
        result["first_candidate_correct"] += int(bool(hits and hits[0]))
        result["deferred_jobs"] += int(not decided_alone)
        result["deferred_first_correct"] += int(bool(not decided_alone and hits and hits[0]))
        result["correct_in_candidates"] += int(any(hits))
    return dict(result)


def pct(numerator: int, denominator: int) -> str:
    return f"{100 * numerator / denominator:.1f}%" if denominator else "n/a"


def main() -> None:
    path = ROOT / "tests/data/goals.json"
    goals = json.loads(path.read_text(encoding="utf-8"))
    rows = [
        (goal["goal"], measure([(job[0], job[1]) for job in goal["jobs"]]))
        for goal in goals
    ]
    all_jobs = [(job[0], job[1]) for goal in goals for job in goal["jobs"]]
    total = measure(all_jobs)
    deferred = total["deferred_jobs"]
    deferred_first = total["deferred_first_correct"]

    print("Goal benchmark: tests/data/goals.json")
    print(f"Goals: {len(goals)} · jobs: {total['jobs']}")
    print()
    print("| Goal | Jobs | Decided alone | Alone correct | First correct | Correct visible |")
    print("|---|---:|---:|---:|---:|---:|")
    for name, stats in rows:
        print(
            f"| {name} | {stats['jobs']} | {stats['decided_alone']} | "
            f"{stats['decided_alone_correct']} | {stats['first_candidate_correct']} | "
            f"{stats['correct_in_candidates']} |"
        )
    print(
        f"| **Total** | **{total['jobs']}** | **{total['decided_alone']}** | "
        f"**{total['decided_alone_correct']}** | **{total['first_candidate_correct']}** | "
        f"**{total['correct_in_candidates']}** |"
    )
    print()
    print(
        "Automatic precision: "
        f"{pct(total['decided_alone_correct'], total['decided_alone'])}. "
        "Deferred first-candidate accuracy: "
        f"{pct(deferred_first, deferred)}. "
        "Candidate-set coverage: "
        f"{pct(total['correct_in_candidates'], total['jobs'])}."
    )


if __name__ == "__main__":
    main()
