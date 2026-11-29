"""Repeat-run timing and reliability benchmark, in the spirit of SeqKit's benchmark."""

from __future__ import annotations

import csv
import statistics
from pathlib import Path

from .demo import examples_dir
from .profiles import ARGUMENTS
from .runner import run


def measure(repeats: int = 3) -> list[dict]:
    folder = examples_dir()
    rows = []
    for tool, arguments in ARGUMENTS.items():
        args = [str(folder / a) if (folder / a).exists() else a for a in arguments]
        timings = []
        successes = 0
        for _ in range(repeats):
            result = run(tool, args, timeout=60)
            timings.append(result.seconds)
            successes += int(result.ok)
        rows.append(
            {
                "tool": tool,
                "runs": repeats,
                "successes": successes,
                "mean_seconds": round(statistics.mean(timings), 4),
                "min_seconds": round(min(timings), 4),
                "max_seconds": round(max(timings), 4),
            }
        )
    return rows


def write_benchmark(rows: list[dict], path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["tool", "runs", "successes", "mean_seconds", "min_seconds", "max_seconds"],
        )
        writer.writeheader()
        writer.writerows(rows)
    return target
