"""Local web dashboard using only the Python standard library."""

from __future__ import annotations

import html
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .runner import Result, run
from .tools import TOOLS, describe


def page(results: list[Result] | None = None) -> str:
    options = "".join(f"<option value='{name}'>{name}</option>" for name in TOOLS)
    rows = ""
    for item in results or []:
        rows += (
            "<tr><td>"
            + html.escape(item.tool)
            + "</td><td>"
            + ("ok" if item.ok else "failed")
            + "</td><td><pre>"
            + html.escape(item.stdout[:2000])
            + "</pre></td></tr>"
        )
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Genome Lab</title>
<style>body{{font:15px system-ui;background:#0b1220;color:#e6eef7;margin:2rem}}
form{{background:#16213a;padding:1rem;border-radius:8px}}input,select,button{{padding:.5rem;margin:.25rem}}
pre{{white-space:pre-wrap;color:#a8d8e8}}table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #37474f;padding:.4rem}}</style></head><body>
<h1>Genome Lab</h1><p>Run any of the {len(TOOLS)} bundled analyses. Files must be on this machine.</p>
<form method="post" action="/run"><select name="tool">{options}</select>
<input name="args" placeholder="arguments, space separated" size="60">
<button type="submit">Run</button></form>
<pre>{html.escape(describe())}</pre>
<table><thead><tr><th>Tool</th><th>Status</th><th>Output</th></tr></thead><tbody>{rows}</tbody></table>
</body></html>"""


def make_handler():
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = page().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            data = parse_qs(self.rfile.read(length).decode("utf-8"))
            tool = data.get("tool", [""])[0]
            args = data.get("args", [""])[0].split()
            try:
                result = run(tool, args)
            except Exception as exc:
                result = Result(tool, False, "", stderr=str(exc))
            body = page([result]).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_args):
            return

    return Handler


def serve(port: int = 8765) -> None:
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler())
    print(f"Genome Lab dashboard: http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
