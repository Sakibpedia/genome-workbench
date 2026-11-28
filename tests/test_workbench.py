from pathlib import Path

import pytest

from genomeworkbench.demo import demo
from genomeworkbench.report import render, write_report
from genomeworkbench.runner import Result, ValidationError, run, validate
from genomeworkbench.tools import TOOLS, describe, executable


def test_registry_has_twenty_tools():
    assert len(TOOLS) == 20
    assert "gc-content" in TOOLS and "crispr-guide" in TOOLS
    assert "Available analyses" in describe()


def test_validation_rejects_missing_file_and_unknown_tool():
    with pytest.raises(ValidationError):
        validate("gc-content", ["missing.fasta"])
    with pytest.raises(ValidationError):
        validate("no-such-tool", [])


def test_run_executes_real_binary(tmp_path: Path):
    fasta = tmp_path / "sample.fasta"
    fasta.write_text(">sample\nAAGCCT\n", encoding="utf-8")
    exe = executable("gc-content")
    if not exe.exists():
        pytest.skip("bundled executables not built")
    result = run("gc-content", [str(fasta)])
    assert result.ok, result.stderr
    assert result.data[0]["gc_percent"] == 50


def test_html_report(tmp_path: Path):
    results = [Result("gc-content", True, "x", stdout="ok")]
    text = render(results)
    assert "gc-content" in text and "1 analyses, 1 successful" in text
    target = write_report(results, tmp_path / "report.html")
    assert target.exists()


def test_demo_runs_every_tool(tmp_path: Path):
    results, target = demo(str(tmp_path / "demo.html"))
    assert len(results) == 20
    assert all(r.ok for r in results), [r.tool for r in results if not r.ok]
    assert target.exists()
