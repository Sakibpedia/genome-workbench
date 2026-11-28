"""Batch processing across many input files."""

from __future__ import annotations

from pathlib import Path

from .runner import Result, run


def batch_run(
    tool: str,
    paths: list[Path],
    extra: list[str] | None = None,
    timeout: int = 120,
) -> list[Result]:
    extra = extra or []
    results = []
    for path in paths:
        results.append(run(tool, [str(path), *extra], timeout=timeout))
    return results
