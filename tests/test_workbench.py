from pathlib import Path

import pytest

import bz2
import gzip
import lzma

from genomeworkbench.benchmark import measure, write_benchmark
from genomeworkbench.formatcheck import validate as validate_format
from genomeworkbench.demo import demo
from genomeworkbench.mcp import handle as mcp_handle
from genomeworkbench.profiles import PROFILES, run_profile
from genomeworkbench.provenance import append
from genomeworkbench.report import render, write_csv, write_report
from genomeworkbench.sampling import records as read_records
from genomeworkbench.sampling import sample as subsample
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


@pytest.mark.parametrize("suffix, opener", [(".gz", gzip.open), (".bz2", bz2.open), (".xz", lzma.open)])
def test_compressed_inputs_are_decompressed(tmp_path: Path, suffix, opener):
    raw = tmp_path / "sample.fasta"
    raw.write_text(">s\nAAGCCT\n", encoding="utf-8")
    packed = tmp_path / ("sample.fasta" + suffix)
    with opener(packed, "wb") as handle:
        handle.write(raw.read_bytes())
    result = run("gc-content", [str(packed)])
    assert result.ok, result.stderr
    assert result.data[0]["gc_percent"] == 50


def test_format_validation_detects_length_mismatch(tmp_path: Path):
    good = tmp_path / "good.fastq"
    good.write_text("@r1\nACGT\n+\nIIII\n", encoding="utf-8")
    assert validate_format(good)["valid"] is True
    bad = tmp_path / "bad.fastq"
    bad.write_text("@r1\nACGTAC\n+\nIIII\n", encoding="utf-8")
    result = validate_format(bad)
    assert result["valid"] is False
    assert any("lengths differ" in error for error in result["errors"])


def test_truncated_compressed_input_reports_error(tmp_path: Path):
    good = gzip.compress(b">s\nAAGCCT\n")
    broken = tmp_path / "broken.fasta.gz"
    broken.write_bytes(good[:-6])
    result = run("gc-content", [str(broken)])
    assert not result.ok
    assert "compressed input" in result.stderr


def test_mcp_protocol():
    init = mcp_handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init["result"]["serverInfo"]["name"] == "genome-lab"
    listing = mcp_handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert len(listing["result"]["tools"]) == 20
    unknown = mcp_handle({"jsonrpc": "2.0", "id": 3, "method": "nope"})
    assert unknown["error"]["code"] == -32601


def test_audit_and_csv(tmp_path: Path):
    results = [Result("gc-content", True, "x", stdout="ok")]
    audit = append(results, tmp_path / "audit.jsonl", [])
    assert "gc-content" in audit.read_text(encoding="utf-8")
    csv_path = write_csv(results, tmp_path / "summary.csv")
    assert "tool,ok,seconds,stdout,stderr" in csv_path.read_text(encoding="utf-8")


def test_profiles(tmp_path: Path):
    assert len(PROFILES) >= 5
    from genomeworkbench.demo import examples_dir
    results = run_profile("qc", examples_dir())
    assert len(results) == 4 and all(r.ok for r in results)


def test_report_contains_svg_chart(tmp_path: Path):
    results = [Result("gc-content", True, "x", stdout="ok", seconds=0.25)]
    text = render(results)
    assert "<svg" in text and "Timing overview" in text


def test_benchmark(tmp_path: Path):
    rows = measure(repeats=1)
    assert len(rows) == 20
    assert all(r["successes"] == 1 for r in rows)
    target = write_benchmark(rows, tmp_path / "bench.csv")
    assert "mean_seconds" in target.read_text(encoding="utf-8")


def test_seeded_subsampling_is_deterministic(tmp_path: Path):
    source = tmp_path / "reads.fastq"
    source.write_text(
        "".join(f"@r{i}\nACGTACGTAC\n+\nIIIIIIIIII\n" for i in range(20)),
        encoding="utf-8",
    )
    first = subsample(source, tmp_path / "a.fastq", seed=42, number=5)
    second = subsample(source, tmp_path / "b.fastq", seed=42, number=5)
    assert first["selected_records"] == 5
    assert (tmp_path / "a.fastq").read_text() == (tmp_path / "b.fastq").read_text()
    assert len(read_records(tmp_path / "a.fastq")) == 5
    assert subsample(source, tmp_path / "c.fastq", seed=7, fraction=0.25)["selected_records"] >= 0


def test_fastq_long_read_metrics(tmp_path: Path):
    fastq = tmp_path / "reads.fastq"
    fastq.write_text("@r1\nAAGCCT\n+\nIIIIII\n@r2\nAAGCCT\n+\nFFFFFF\n", encoding="utf-8")
    result = run("fastq-qc", [str(fastq)])
    assert result.ok, result.stderr
    assert result.data["records"] == 2
    assert result.data["read_n50"] == 6
    assert result.data["duplicate_reads"] == 1
    assert result.data["q20_percent"] > 0
    assert result.data["adapter_signal"] is True
    assert result.data["adapter_candidates"][0]["count"] == 2
