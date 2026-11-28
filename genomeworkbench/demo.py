"""One-command demonstration over the bundled example data."""

from __future__ import annotations

from pathlib import Path

from .batch import batch_run
from .report import write_report
from .runner import Result, run


def examples_dir() -> Path:
    from .tools import bin_dir

    beside = bin_dir().parent / "examples"
    if beside.exists():
        return beside
    return Path(__file__).resolve().parent.parent / "examples"


def demo(report: str = "demo-report.html") -> tuple[list[Result], Path]:
    folder = examples_dir()
    quick = [
        ("gc-content", ["sample.fasta"]),
        ("fasta-stats", ["sample.fasta"]),
        ("kmer-counter", ["sample.fasta", "3", "5"]),
        ("codon-usage", ["sample.fasta"]),
        ("orf-finder", ["sample.fasta", "1"]),
        ("protein-translate", ["sample.fasta"]),
        ("fastq-qc", ["sample.fastq"]),
        ("primer-tm", ["ATGCGCATGCGCATGC"]),
        ("restriction-sites", ["sample.fasta"]),
        ("genome-n50", ["sample.fasta"]),
        ("needleman-wunsch", ["sample.fasta", "sample2.fasta"]),
        ("smith-waterman", ["sample.fasta", "sample2.fasta"]),
        ("cpg-islands", ["sample.fasta"]),
        ("snv-effect", ["sample.fasta", "4", "a"]),
        ("phylo-distance", ["sample.fasta", "sample2.fasta", "correct"]),
        ("crispr-guide", ["sample.fasta", "20"]),
        ("haplotype-majority", ["reads.fasta"]),
        ("plasmid-cuts", ["sample.fasta", "EcoRI", "BamHI"]),
        ("allele-frequency", ["sample.vcf"]),
        ("genome-diff", ["sample.fasta", "sample2.fasta"]),
    ]
    results: list[Result] = []
    for tool, arguments in quick:
        args = [str(folder / a) if (folder / a).exists() else a for a in arguments]
        try:
            results.append(run(tool, args, timeout=60))
        except Exception as exc:
            results.append(Result(tool, False, "", stderr=str(exc)))
    return results, write_report(results, report)
