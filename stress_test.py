"""Exercise every bundled analysis through the real workbench executable."""

import json
import random
import subprocess
from pathlib import Path

ROOT = Path(r"D:\genome-workbench")
FIX = ROOT / "verify"
FIX.mkdir(exist_ok=True)
EXE = ROOT / "dist" / "genome-lab.exe"

rng = random.Random(42)
seq1 = "".join(rng.choice("ACGT") for _ in range(300))
seq1 = seq1[:100] + "GAATTC" + seq1[106:200] + "GGATCC" + seq1[206:290] + "AGG" + seq1[293:]
seq2 = seq1[:50] + "A" + seq1[51:150] + "G" + seq1[151:]

(FIX / "sample.fasta").write_text(f">sample\n{seq1}\n", encoding="utf-8")
(FIX / "sample2.fasta").write_text(f">sample2\n{seq2}\n", encoding="utf-8")
(FIX / "reads.fasta").write_text(
    f">r1\n{seq1[:120]}\n>r2\n{seq1[:120]}\n>r3\n{seq1[:120]}\n", encoding="utf-8"
)
(FIX / "sample.fastq").write_text(
    "@r1\n" + seq1[:80] + "\n+\n" + "I" * 80 + "\n", encoding="utf-8"
)
(FIX / "sample.vcf").write_text(
    "##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"
    "chr1\t100\t.\tA\tG\t.\tPASS\tAF=0.25;DP=40\n",
    encoding="utf-8",
)

CASES = [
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
    ("snv-effect", ["sample.fasta", "4", "A"]),
    ("phylo-distance", ["sample.fasta", "sample2.fasta", "correct"]),
    ("crispr-guide", ["sample.fasta", "20"]),
    ("haplotype-majority", ["reads.fasta"]),
    ("plasmid-cuts", ["sample.fasta", "EcoRI", "BamHI"]),
    ("allele-frequency", ["sample.vcf"]),
    ("genome-diff", ["sample.fasta", "sample2.fasta"]),
]

failed = []
for tool, arguments in CASES:
    args = [str(FIX / a) if a.endswith((".fasta", ".fastq", ".vcf")) else a for a in arguments]
    proc = subprocess.run([str(EXE), "run", tool, *args], capture_output=True, text=True, timeout=120)
    try:
        result = json.loads(proc.stdout)
        ok = result.get("ok", False)
        detail = result.get("stderr", "")[:200]
    except json.JSONDecodeError:
        ok, detail = False, proc.stderr[:200]
    if ok:
        print(f"OK   {tool}")
    else:
        failed.append(tool)
        print(f"FAIL {tool}: {detail}")

print(f"\n{len(CASES) - len(failed)}/{len(CASES)} passed")
