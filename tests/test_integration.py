"""End-to-end check of all twenty bundled analysis executables."""

import random
from pathlib import Path

import pytest

from genomeworkbench.runner import run

CASES = {
    "gc-content": ["sample.fasta"],
    "fasta-stats": ["sample.fasta"],
    "kmer-counter": ["sample.fasta", "3", "5"],
    "codon-usage": ["sample.fasta"],
    "orf-finder": ["sample.fasta", "1"],
    "protein-translate": ["sample.fasta"],
    "fastq-qc": ["sample.fastq"],
    "primer-tm": ["ATGCGCATGCGCATGC"],
    "restriction-sites": ["sample.fasta"],
    "genome-n50": ["sample.fasta"],
    "needleman-wunsch": ["sample.fasta", "sample2.fasta"],
    "smith-waterman": ["sample.fasta", "sample2.fasta"],
    "cpg-islands": ["sample.fasta"],
    "snv-effect": ["sample.fasta", "4", "a"],
    "phylo-distance": ["sample.fasta", "sample2.fasta", "correct"],
    "crispr-guide": ["sample.fasta", "20"],
    "haplotype-majority": ["reads.fasta"],
    "plasmid-cuts": ["sample.fasta", "EcoRI", "BamHI"],
    "allele-frequency": ["sample.vcf"],
    "genome-diff": ["sample.fasta", "sample2.fasta"],
}


@pytest.fixture(scope="module")
def fixtures(tmp_path_factory):
    root = tmp_path_factory.mktemp("genomes")
    rng = random.Random(42)
    seq1 = "".join(rng.choice("ACGT") for _ in range(300))
    seq1 = seq1[:100] + "GAATTC" + seq1[106:200] + "GGATCC" + seq1[206:290] + "AGG" + seq1[293:]
    (root / "sample.fasta").write_text(f">sample\n{seq1}\n", encoding="utf-8")
    (root / "sample2.fasta").write_text(f">sample2\n{seq1[:50]}A{seq1[51:]}\n", encoding="utf-8")
    (root / "reads.fasta").write_text(f">r1\n{seq1[:120]}\n>r2\n{seq1[:120]}\n", encoding="utf-8")
    (root / "sample.fastq").write_text("@r1\n" + seq1[:80] + "\n+\n" + "I" * 80 + "\n", encoding="utf-8")
    (root / "sample.vcf").write_text(
        "##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"
        "chr1\t100\t.\tA\tG\t.\tPASS\tAF=0.25;DP=40\n",
        encoding="utf-8",
    )
    return root


@pytest.mark.parametrize("tool, arguments", CASES.items())
def test_all_tools_run(tool, arguments, fixtures: Path):
    args = [str(fixtures / a) if (fixtures / a).exists() else a for a in arguments]
    result = run(tool, args, timeout=60)
    assert result.ok, f"{tool}: {result.stderr}"
