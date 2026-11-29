"""Reproducible FASTA/FASTQ subsampling with explicit seeds."""

from __future__ import annotations

import bz2
import gzip
import lzma
import random
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, TextIO


@contextmanager
def open_text(path: str | Path) -> Iterator[TextIO]:
    name = str(path)
    opener = None
    for suffix, candidate in ((".gz", gzip.open), (".bz2", bz2.open), (".xz", lzma.open)):
        if name.endswith(suffix):
            opener = candidate
            break
    handle = opener(name, "rt", encoding="utf-8") if opener else open(name, "r", encoding="utf-8")
    try:
        yield handle
    finally:
        handle.close()


def records(path: str | Path) -> list[list[str]]:
    """Read FASTA (header-led blocks) or FASTQ (four-line groups)."""
    with open_text(path) as handle:
        lines = handle.read().splitlines()
    if not lines:
        return []
    if lines[0].startswith("@"):
        return [lines[i : i + 4] for i in range(0, len(lines), 4) if len(lines[i : i + 4]) == 4]
    grouped: list[list[str]] = []
    current: list[str] = []
    for line in lines:
        if line.startswith(">"):
            if current:
                grouped.append(current)
            current = [line]
        elif current:
            current.append(line)
    if current:
        grouped.append(current)
    return grouped


def sample(
    source: str | Path,
    target: str | Path,
    seed: int = 1,
    number: int | None = None,
    fraction: float | None = None,
) -> dict:
    if (number is None) == (fraction is None):
        raise ValueError("provide exactly one of --number or --fraction")
    items = records(source)
    rng = random.Random(seed)
    if number is not None:
        if number < 0:
            raise ValueError("--number cannot be negative")
        chosen = sorted(rng.sample(range(len(items)), min(number, len(items))))
    else:
        if not 0 <= fraction <= 1:
            raise ValueError("--fraction must be between 0 and 1")
        chosen = [i for i in range(len(items)) if rng.random() < fraction]

    destination = Path(target)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="\n") as handle:
        for index in chosen:
            handle.write("\n".join(items[index]) + "\n")
    return {
        "source": str(source),
        "output": str(destination),
        "mode": "number" if number is not None else "fraction",
        "seed": seed,
        "total_records": len(items),
        "selected_records": len(chosen),
    }
