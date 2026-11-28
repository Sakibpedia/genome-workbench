"""Unified command line interface."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .batch import batch_run
from .report import write_report
from .runner import ValidationError, run
from .tools import TOOLS, describe
from .web import serve


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="genome-lab", description="Integrated genome analysis workbench")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("list", help="list available analyses")
    p = sub.add_parser("run", help="run one analysis")
    p.add_argument("tool")
    p.add_argument("args", nargs="*")

    p = sub.add_parser("batch", help="run an analysis over many files")
    p.add_argument("tool")
    p.add_argument("paths", nargs="+")
    p.add_argument("--extra", nargs="*", default=[])
    p.add_argument("--report", default="report.html")

    p = sub.add_parser("serve", help="start the local web dashboard")
    p.add_argument("--port", type=int, default=8765)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "list":
        print(describe())
    elif args.command == "run":
        try:
            result = run(args.tool, args.args)
        except ValidationError as exc:
            raise SystemExit(f"error: {exc}")
        print(json.dumps(result.as_dict(), indent=2))
        if not result.ok:
            raise SystemExit(1)
    elif args.command == "batch":
        results = batch_run(args.tool, [Path(p) for p in args.paths], args.extra)
        target = write_report(results, args.report)
        print(f"report: {target.resolve()}")
        print(f"successful: {sum(r.ok for r in results)}/{len(results)}")
    elif args.command == "serve":
        serve(args.port)


if __name__ == "__main__":
    main()
