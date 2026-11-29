"""Structural validation for FASTA and FASTQ files."""

from __future__ import annotations

from pathlib import Path

from .sampling import open_text


def validate(path: str | Path, max_errors: int = 20) -> dict:
    with open_text(path) as handle:
        lines = handle.read().splitlines()
    errors: list[str] = []
    format_name = "fastq" if lines and lines[0].startswith("@") else "fasta"
    records = 0

    if format_name == "fastq":
        if len(lines) % 4:
            errors.append(f" FASTQ line count {len(lines)} is not a multiple of four")
        for index in range(0, len(lines), 4):
            group = lines[index : index + 4]
            records += 1
            position = index + 1
            if len(group) < 4:
                errors.append(f" line {position}: incomplete FASTQ record")
                continue
            if not group[0].startswith("@"):
                errors.append(f" line {position}: expected @ header")
            if not group[2].startswith("+"):
                errors.append(f" line {position + 2}: expected + separator")
            if len(group[1]) != len(group[3]):
                errors.append(
                    f" line {position}: sequence ({len(group[1])}) and quality ({len(group[3])}) lengths differ"
                )
            if len(errors) >= max_errors:
                break
    else:
        current_header = False
        for number, line in enumerate(lines, 1):
            if line.startswith(">"):
                records += 1
                current_header = True
            elif not line.strip():
                errors.append(f" line {number}: empty sequence line")
            elif not current_header:
                errors.append(f" line {number}: sequence before first header")
            if len(errors) >= max_errors:
                break

    return {
        "path": str(path),
        "format": format_name,
        "lines": len(lines),
        "records": records,
        "valid": not errors,
        "errors": errors,
    }
