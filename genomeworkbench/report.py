"""Self-contained HTML report generation."""

from __future__ import annotations

import csv
import html
from pathlib import Path

from .runner import Result


def render(results: list[Result], title: str = "Genome Lab report") -> str:
    rows = []
    for item in results:
        status = "ok" if item.ok else "failed"
        rows.append(
            "<tr>"
            f"<td>{html.escape(item.tool)}</td>"
            f"<td class='{status}'>{status}</td>"
            f"<td>{item.seconds:.2f}</td>"
            f"<td><pre>{html.escape(item.stdout[:4000])}</pre></td>"
            f"<td><pre>{html.escape(item.stderr[:1000])}</pre></td>"
            "</tr>"
        )
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>
body{{font:14px system-ui;background:#0b1220;color:#e6eef7;margin:2rem}}
table{{border-collapse:collapse;width:100%}} th,td{{border:1px solid #37474f;padding:.5rem;vertical-align:top}}
pre{{white-space:pre-wrap;font:12px ui-monospace;color:#a8d8e8}}
.ok{{color:#80cbc4}} .failed{{color:#ff8a80}}
</style></head><body>
<h1>{html.escape(title)}</h1>
<p>{len(results)} analyses, {sum(r.ok for r in results)} successful.</p>
<table><thead><tr><th>Tool</th><th>Status</th><th>Seconds</th><th>Output</th><th>Errors</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
</body></html>"""


def write_report(results: list[Result], path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render(results), encoding="utf-8")
    return target


def write_csv(results: list[Result], path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["tool", "ok", "seconds", "stdout", "stderr"])
        for item in results:
            writer.writerow([item.tool, item.ok, round(item.seconds, 3), item.stdout, item.stderr])
    return target
