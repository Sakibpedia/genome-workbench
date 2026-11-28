"""Reproducibility audit trail: one JSON line per analysis run."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from .runner import Result


def sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def entry(result: Result, inputs: list[str]) -> dict:
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tool": result.tool,
        "ok": result.ok,
        "seconds": round(result.seconds, 3),
        "inputs": [{"path": str(p), "sha256": sha256(p)} for p in inputs if Path(p).exists()],
        "stdout_bytes": len(result.stdout.encode("utf-8")),
        "stderr": result.stderr[:500],
    }


def append(results: list[Result], path: str | Path, inputs: list[str] | None = None) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    inputs = inputs or []
    with target.open("a", encoding="utf-8") as handle:
        for result in results:
            handle.write(json.dumps(entry(result, inputs), sort_keys=True) + "\n")
    return target
