"""Named analysis panels, analogous to a small workflow."""

from __future__ import annotations

from pathlib import Path

from .runner import Result, run

PROFILES: dict[str, list[str]] = {
    "qc": ["gc-content", "fasta-stats", "fastq-qc", "genome-n50"],
    "assembly": ["orf-finder", "protein-translate", "kmer-counter", "codon-usage", "haplotype-majority"],
    "variant": ["snv-effect", "allele-frequency", "genome-diff"],
    "engineering": ["primer-tm", "restriction-sites", "crispr-guide", "plasmid-cuts"],
    "evolution": ["needleman-wunsch", "smith-waterman", "phylo-distance", "cpg-islands"],
}

ARGUMENTS: dict[str, list[str]] = {
    "gc-content": ["sample.fasta"],
    "fasta-stats": ["sample.fasta"],
    "fastq-qc": ["sample.fastq"],
    "genome-n50": ["sample.fasta"],
    "orf-finder": ["sample.fasta", "1"],
    "protein-translate": ["sample.fasta"],
    "kmer-counter": ["sample.fasta", "3", "5"],
    "codon-usage": ["sample.fasta"],
    "haplotype-majority": ["reads.fasta"],
    "snv-effect": ["sample.fasta", "4", "a"],
    "allele-frequency": ["sample.vcf"],
    "genome-diff": ["sample.fasta", "sample2.fasta"],
    "primer-tm": ["ATGCGCATGCGCATGC"],
    "restriction-sites": ["sample.fasta"],
    "crispr-guide": ["sample.fasta", "20"],
    "plasmid-cuts": ["sample.fasta", "EcoRI", "BamHI"],
    "needleman-wunsch": ["sample.fasta", "sample2.fasta"],
    "smith-waterman": ["sample.fasta", "sample2.fasta"],
    "phylo-distance": ["sample.fasta", "sample2.fasta", "correct"],
    "cpg-islands": ["sample.fasta"],
}


def available() -> str:
    return "\n".join(f"  {name:<14} {', '.join(tools)}" for name, tools in PROFILES.items())


def run_profile(name: str, folder: Path) -> list[Result]:
    if name not in PROFILES:
        raise ValueError(f"unknown profile: {name}. Available: {', '.join(PROFILES)}")
    results = []
    for tool in PROFILES[name]:
        args = [str(folder / a) if (folder / a).exists() else a for a in ARGUMENTS[tool]]
        results.append(run(tool, args, timeout=60))
    return results
