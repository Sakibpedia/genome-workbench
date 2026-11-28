"""Registry of the twenty bundled genome-analysis executables."""

from __future__ import annotations

import sys
from pathlib import Path

TOOLS: dict[str, dict[str, object]] = {
    "gc-content": {"args": ["<fasta>"], "use": "GC and AT percentage, ambiguous bases"},
    "fasta-stats": {"args": ["<fasta>"], "use": "FASTA inventory and N content"},
    "kmer-counter": {"args": ["<fasta>", "<k>", "[top]"], "use": "Canonical k-mer frequencies"},
    "codon-usage": {"args": ["<fasta>"], "use": "Codon frequencies and RSCU"},
    "orf-finder": {"args": ["<fasta>", "[min_aa]"], "use": "Open reading frames"},
    "protein-translate": {"args": ["<fasta>"], "use": "Six-frame translation"},
    "fastq-qc": {"args": ["<fastq>"], "use": "Phred quality report"},
    "primer-tm": {"args": ["<sequence>"], "use": "Primer Tm and GC clamp"},
    "restriction-sites": {"args": ["<fasta>"], "use": "Restriction enzyme sites"},
    "genome-n50": {"args": ["<fasta>"], "use": "Assembly N50 and L50"},
    "needleman-wunsch": {"args": ["<fasta>", "<fasta>"], "use": "Global alignment"},
    "smith-waterman": {"args": ["<fasta>", "<fasta>"], "use": "Local alignment"},
    "cpg-islands": {"args": ["<fasta>"], "use": "CpG island detection"},
    "snv-effect": {"args": ["<fasta>", "<pos>", "<alt>"], "use": "Variant effect annotation"},
    "phylo-distance": {"args": ["<fasta>", "<fasta>", "[correct]"], "use": "Pairwise genetic distance"},
    "crispr-guide": {"args": ["<fasta>", "[length]"], "use": "CRISPR guide candidates"},
    "haplotype-majority": {"args": ["<fasta>"], "use": "Majority-rule consensus"},
    "plasmid-cuts": {"args": ["<fasta>", "<enzyme1>", "<enzyme2>"], "use": "Double-digest fragments"},
    "allele-frequency": {"args": ["<vcf>"], "use": "Allele frequencies from VCF"},
    "genome-diff": {"args": ["<fasta>", "<fasta>"], "use": "Substitution sites between sequences"},
}


def bin_dir() -> Path:
    if getattr(sys, "frozen", False):
        # Preferred: a slim exe with bin/ beside it in dist/.
        beside = Path(sys.executable).resolve().parent / "bin"
        if beside.exists():
            return beside
        # Fallback: a fully self-contained onefile bundle.
        return Path(getattr(sys, "_MEIPASS", "")) / "bin"
    return Path(__file__).resolve().parent.parent / "bin"


def executable(name: str) -> Path:
    path = bin_dir() / f"{name}.exe"
    if not path.exists() and not sys.platform.startswith("win"):
        path = bin_dir() / name
    return path


def describe() -> str:
    lines = ["Available analyses:"]
    for name, spec in TOOLS.items():
        lines.append(f"  {name:<20} {spec['use']:<42} args: {' '.join(spec['args'])}")
    return "\n".join(lines)
