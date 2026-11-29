"""Unified command line interface."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import __version__
from .batch import batch_run
from .benchmark import measure, write_benchmark
from .mcp import serve as serve_mcp
from .demo import demo, examples_dir
from .formatcheck import validate as validate_format
from .profiles import available as profiles_available
from .profiles import run_profile
from .provenance import append as append_audit
from .report import write_csv, write_report
from .runner import ValidationError, run
from .sampling import sample as sample_records
from .tools import TOOLS, describe
from .web import serve


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="genome-lab", description="Integrated genome analysis workbench")
    parser.add_argument("--version", action="version", version=f"genome-lab {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="list available analyses")
    p = sub.add_parser("profiles", help="list analysis panels")
    p.add_argument("--details", action="store_true")

    p = sub.add_parser("run", help="run one analysis")
    p.add_argument("tool")
    p.add_argument("args", nargs="*")
    p.add_argument("--output", help="save the JSON result to this file")
    p.add_argument("--audit", help="append audit records to this JSONL file")

    p = sub.add_parser("batch", help="run an analysis over many files")
    p.add_argument("tool")
    p.add_argument("paths", nargs="+")
    p.add_argument("--extra", nargs="*", default=[])
    p.add_argument("--report", default="report.html")
    p.add_argument("--csv", help="also write a CSV summary")
    p.add_argument("--audit", help="append audit records to this JSONL file")

    p = sub.add_parser("demo", help="run all 20 analyses on bundled sample data")
    p.add_argument("--report", default="demo-report.html")
    p.add_argument("--csv", help="also write a CSV summary")
    p.add_argument("--audit", help="append audit records to this JSONL file")

    p = sub.add_parser("profile", help="run a named analysis panel")
    p.add_argument("name")
    p.add_argument("--report", default="profile-report.html")
    p.add_argument("--csv", help="also write a CSV summary")
    p.add_argument("--audit", help="append audit records to this JSONL file")

    p = sub.add_parser("validate", help="check FASTA/FASTQ structure and report errors")
    p.add_argument("file")

    p = sub.add_parser("sample", help="reproducibly subsample a FASTA or FASTQ file")
    p.add_argument("source")
    p.add_argument("output")
    p.add_argument("--seed", type=int, default=1)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--number", type=int)
    group.add_argument("--fraction", type=float)

    p = sub.add_parser("benchmark", help="repeat every analysis and report timing statistics")
    p.add_argument("--repeats", type=int, default=3)
    p.add_argument("--csv", default="benchmark.csv")

    p = sub.add_parser("serve", help="start the local web dashboard")
    p.add_argument("--port", type=int, default=8765)
    sub.add_parser("mcp", help="serve analyses over MCP-style stdio JSON-RPC for AI agents")
    return parser


def finish(results: list[Path] | list, args: argparse.Namespace, report: Path) -> None:
    if getattr(args, "csv", None):
        target = write_csv(results, args.csv)
        print(f"csv: {target.resolve()}")
    if getattr(args, "audit", None):
        target = append_audit(results, args.audit)
        print(f"audit: {target.resolve()}")
    print(f"report: {Path(report).resolve()}")
    print(f"successful: {sum(r.ok for r in results)}/{len(results)}")


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "list":
        print(describe())
    elif args.command == "profiles":
        print(profiles_available())
    elif args.command == "run":
        try:
            result = run(args.tool, args.args)
        except ValidationError as exc:
            raise SystemExit(f"error: {exc}")
        text = json.dumps(result.as_dict(), indent=2)
        print(text)
        if args.output:
            target = Path(args.output)
            target.write_text(text, encoding="utf-8")
            print(f"saved: {target.resolve()}")
        if args.audit:
            target = append_audit([result], args.audit, args.args)
            print(f"audit: {target.resolve()}")
        if not result.ok:
            raise SystemExit(1)
    elif args.command == "batch":
        results = batch_run(args.tool, [Path(p) for p in args.paths], args.extra)
        finish(results, args, write_report(results, args.report))
    elif args.command == "demo":
        results, report = demo(args.report)
        finish(results, args, report)
        if any(not r.ok for r in results):
            raise SystemExit(1)
    elif args.command == "profile":
        try:
            results = run_profile(args.name, examples_dir())
        except ValueError as exc:
            raise SystemExit(str(exc))
        finish(results, args, write_report(results, args.report))
        if any(not r.ok for r in results):
            raise SystemExit(1)
    elif args.command == "validate":
        outcome = validate_format(args.file)
        print(json.dumps(outcome, indent=2))
        if not outcome["valid"]:
            raise SystemExit(1)
    elif args.command == "sample":
        try:
            outcome = sample_records(args.source, args.output, args.seed, args.number, args.fraction)
        except ValueError as exc:
            raise SystemExit(f"error: {exc}")
        print(json.dumps(outcome, indent=2))
    elif args.command == "benchmark":
        rows = measure(args.repeats)
        target = write_benchmark(rows, args.csv)
        print(f"benchmark: {target.resolve()}")
        print(f"tools: {len(rows)}, all successful: {all(r['successes'] == args.repeats for r in rows)}")
    elif args.command == "serve":
        serve(args.port)
    elif args.command == "mcp":
        serve_mcp()


if __name__ == "__main__":
    main()
