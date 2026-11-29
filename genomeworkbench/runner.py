"""Execution engine with validation, gzip handling, timeouts and structured results."""

from __future__ import annotations

import bz2
import gzip
import json
import lzma
import subprocess
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from .tools import TOOLS, executable


@dataclass
class Result:
    tool: str
    ok: bool
    command: str
    stdout: str = ""
    stderr: str = ""
    seconds: float = 0.0
    data: object = None

    def as_dict(self) -> dict:
        return asdict(self)


class ValidationError(ValueError):
    pass


def validate(tool: str, arguments: list[str]) -> list[str]:
    if tool not in TOOLS:
        raise ValidationError(f"unknown tool: {tool}")
    required = [a for a in TOOLS[tool]["args"] if not a.startswith("[")]
    if len(arguments) < len(required):
        raise ValidationError(f"{tool} needs: {' '.join(TOOLS[tool]['args'])}")
    cleaned: list[str] = []
    for arg in arguments:
        looks_like_path = arg.endswith((".fasta", ".fa", ".fna", ".fastq", ".vcf", ".txt", ".gz", ".bz2", ".xz")) or "/" in arg or "\\" in arg
        if looks_like_path:
            path = Path(arg)
            if not path.exists():
                raise ValidationError(f"input file not found: {arg}")
            cleaned.append(str(path.resolve()))
        else:
            cleaned.append(arg)
    return cleaned


def prepare_inputs(arguments: list[str]) -> tuple[list[str], list[Path]]:
    """Transparently decompress .gz, .bz2 and .xz inputs to temporary files."""
    prepared: list[str] = []
    temporary: list[Path] = []
    for arg in arguments:
        compressed = next((s for s in (".gz", ".bz2", ".xz") if arg.endswith(s)), None)
        if compressed is None:
            prepared.append(arg)
            continue
        opener = {".gz": gzip.open, ".bz2": bz2.open, ".xz": lzma.open}[compressed]
        handle = tempfile.NamedTemporaryFile(delete=False, suffix="." + Path(arg).stem)
        with opener(arg, "rb") as source:
            handle.write(source.read())
        handle.close()
        temporary.append(Path(handle.name))
        prepared.append(handle.name)
    return prepared, temporary


def run(tool: str, arguments: list[str], timeout: int = 120) -> Result:
    args = validate(tool, arguments)
    temporary: list[Path] = []
    try:
        prepared, temporary = prepare_inputs(args)
        exe = executable(tool)
        if not exe.exists():
            return Result(tool, False, "", stderr=f"missing executable: {exe}")
        command = [str(exe), *prepared]
        started = time.time()
        try:
            proc = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return Result(tool, False, " ".join(command), stderr="timeout", seconds=time.time() - started)
        elapsed = time.time() - started
        data = None
        if proc.stdout.strip():
            try:
                data = json.loads(proc.stdout)
            except json.JSONDecodeError:
                data = None
        return Result(tool, proc.returncode == 0, " ".join(command), proc.stdout, proc.stderr, elapsed, data)
    except (OSError, EOFError, ValueError) as exc:
        return Result(tool, False, "", stderr=f"could not read compressed input: {exc}")
    finally:
        for path in temporary:
            path.unlink(missing_ok=True)
