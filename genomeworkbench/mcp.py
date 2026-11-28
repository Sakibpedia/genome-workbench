"""Minimal MCP-style stdio server exposing the analyses to AI agents."""

from __future__ import annotations

import json
import sys
from typing import Any

from . import __version__
from .runner import ValidationError, run
from .tools import TOOLS


def _schema(name: str) -> dict[str, Any]:
    spec = TOOLS[name]
    return {
        "name": name,
        "description": f"{spec['use']}. Arguments: {' '.join(spec['args'])}",
        "inputSchema": {
            "type": "object",
            "properties": {
                "args": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Positional arguments in the order shown above",
                }
            },
            "required": ["args"],
        },
    }


def handle(message: dict[str, Any]) -> dict[str, Any] | None:
    method = message.get("method")
    request_id = message.get("id")
    if request_id is None:
        return None  # notification

    if method == "initialize":
        result = {
            "protocolVersion": "2026-11-25",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "genome-lab", "version": __version__},
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [_schema(name) for name in TOOLS]}
    elif method == "tools/call":
        params = message.get("params", {})
        name = params.get("name", "")
        arguments = params.get("arguments", {})
        args = arguments.get("args", []) if isinstance(arguments, dict) else arguments
        try:
            outcome = run(name, [str(a) for a in args], timeout=120)
            text = json.dumps(outcome.as_dict(), indent=2)
            result = {"content": [{"type": "text", "text": text}], "isError": not outcome.ok}
        except ValidationError as exc:
            result = {"content": [{"type": "text", "text": str(exc)}], "isError": True}
    else:
        return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": "method not found"}}

    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def serve() -> None:
    for line in sys.stdin:
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
        else:
            response = handle(message)
        if response is not None:
            print(json.dumps(response), flush=True)
