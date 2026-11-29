# Genome Lab

**A complete, installable genome-analysis workbench for Windows.**

Genome Lab is one application that brings together twenty purpose-built bioinformatics tools behind a single command line and a local web dashboard. It is not a collection of loose scripts: it has a unified interface, input validation, timeouts, structured JSON results, batch processing, HTML reporting, bundled executables, tests and documentation.

Author and copyright: **S M Nazmuz Sakib** · sakibpedia@gmail.com · MIT licensed.

## Why this exists

The twenty individual repositories are deliberately small and auditable. That is good for learning and review, but inconvenient for real work. Genome Lab is the production-facing layer:

- one installable Windows executable
- one command (`genome-lab`) instead of twenty
- batch mode over directories of FASTQ/FASTA files
- a self-contained HTML report with status, timing and full output
- a browser dashboard on `127.0.0.1` for interactive runs
- no Python, Go or package manager needed at runtime

## Install

Download the `dist` folder from the Releases page and run `dist\genome-lab.exe`, or build it yourself:

```bat
build.bat
```

The build creates a slim `dist\genome-lab.exe` plus a `dist\bin` folder containing the twenty analysis executables and a `dist\examples` folder with sample data. Keeping the analyzers beside the application (instead of inside it) cuts the executable from 53 MB to roughly 10 MB while remaining a simple copy-and-run folder.

## Command line use cases

### 1. Discover what is available

```bat
genome-lab.exe list
```

### 2. Analyse one genome

```bat
genome-lab.exe run gc-content assembly.fasta
```

Returns structured JSON with the tool name, success flag, command, stdout, stderr, elapsed seconds and parsed data.

### 3. Design a CRISPR experiment

```bat
genome-lab.exe run crispr-guide gene.fasta 20
genome-lab.exe run primer-tm ATGCGCATGCGCATGC
genome-lab.exe run plasmid-cuts plasmid.fasta EcoRI BamHI
```

Three analyses that would otherwise require three separate binaries now share one interface and one output format.

### 4. Batch-process a directory

```bat
genome-lab.exe batch gc-content samples\*.fasta --report qc-report.html
```

Every file is processed independently. A missing or malformed file does not stop the batch. The HTML report records which runs succeeded, how long they took and what they produced.

### 5. Annotate variants

```bat
genome-lab.exe run snv-effect cds.fasta 4 A
genome-lab.exe run allele-frequency cohort.vcf
genome-lab.exe run genome-diff reference.fasta sample.fasta
```

### 6. Interactive dashboard

```bat
genome-lab.exe serve --port 8765
```

Open `http://127.0.0.1:8765`, choose an analysis, type its arguments and read the result in the browser. Useful for technicians who do not use a terminal.

### 7. Run the entire suite on sample data

```bat
genome-lab.exe demo --report demo-report.html
```

Runs all twenty analyses against the bundled examples and reports how many succeeded. This is the quickest way to check that an installation is complete.

### 8. Save one result to a file

```bat
genome-lab.exe run gc-content sample.fasta --output gc.json
```

`--version` prints the installed version.

### 9. Compressed inputs

```bat
genome-lab.exe run gc-content sample.fasta.gz
genome-lab.exe run fasta-stats assembly.fasta.bz2
genome-lab.exe run kmer-counter reads.fastq.xz 5 20
```

`.gz`, `.bz2` and `.xz` FASTA, FASTQ and VCF files are decompressed transparently into temporary files. The original filename is preserved in the audit trail. Damaged or truncated compressed files now produce an explicit failed result with a clear message rather than a traceback or silently empty output (SeqKit issue #610).

### 10. Reproducibility audit

```bat
genome-lab.exe run snv-effect cds.fasta 4 A --audit audit.jsonl
```

Each line records a UTC timestamp, tool, success flag, duration and the SHA-256 of every input file. This is essential when a result must be reproduced months later.

### 11. CSV export

```bat
genome-lab.exe batch gc-content samples\*.fasta --csv summary.csv
```

Useful for importing results into a spreadsheet or LIMS.

### 12. Analysis panels

```bat
genome-lab.exe profiles
genome-lab.exe profile qc --report qc-panel.html
```

Panels (`qc`, `assembly`, `variant`, `engineering`, `evolution`) group related analyses into one workflow, similar to a small nf-core pipeline.

### 13. AI agent integration (MCP-style)

```bat
genome-lab.exe mcp
```

Speaks line-delimited JSON-RPC 2.0 over stdio: `initialize`, `ping`, `tools/list` and `tools/call`. All twenty analyses are exposed as tools with an `args` array, so an AI assistant can discover and run them without learning the CLI. This follows the current wave of genomics MCP servers used to connect sequence analysis to research agents.

### 14. Benchmark every analysis

```bat
genome-lab.exe benchmark --repeats 3 --csv benchmark.csv
```

Runs all twenty analyses repeatedly and writes mean, minimum and maximum seconds plus a success count. HTML reports now include an SVG timing chart, so a slow or failing tool is visible at a glance.

### 16. Validate input before analysis

```bat
genome-lab.exe validate reads.fastq
```

Checks FASTA and FASTQ structure, including four-line FASTQ groups, `@`/`+` markers and sequence-versus-quality lengths. Errors are reported with line numbers and the command exits non-zero, following recurring fastp issue reports (#340, #516, #410).

### 15. Reproducible subsampling

```bat
genome-lab.exe sample reads.fastq subset.fastq --seed 42 --number 1000
genome-lab.exe sample assembly.fasta subset.fasta --seed 42 --fraction 0.25
```

FASTA and FASTQ records (plain, `.gz`, `.bz2`, `.xz`) are sampled with an explicit seed. Exactly one of `--number` or `--fraction` is required, so the semantics cannot be ambiguous. The same seed and input always produce the same output. This responds to current SeqKit issue reports about sampling determinism and documentation.

### Long-read-aware FASTQ QC

`fastq-qc` now reports read-length distribution, read N50, Q20/Q30 percentages, GC content, ambiguous bases, an estimated duplication rate, and an **adapter signal** with the five most frequent 3' 12-mers. The adapter signal follows active 2026 fastp issue reports (#728, #673) about the difficulty of adapter detection. The full rationale is in [RESEARCH.md](RESEARCH.md).

Example request:

```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"gc-content","arguments":{"args":["sample.fasta"]}}}
```

## Bundled analyses

| Category | Tools |
|---|---|
| Sequence composition | gc-content, fasta-stats, cpg-islands, genome-n50 |
| Search and counting | kmer-counter, codon-usage, restriction-sites, genome-diff |
| Genes and variants | orf-finder, protein-translate, snv-effect, allele-frequency |
| Alignment and evolution | needleman-wunsch, smith-waterman, phylo-distance, haplotype-majority |
| Engineering and QC | primer-tm, fastq-qc, crispr-guide, plasmid-cuts |

Each tool has its own repository with a detailed use-case README, tests, a native executable and a cover image:

- [gc-content](https://github.com/Sakibpedia/gc-content) · [fasta-stats](https://github.com/Sakibpedia/fasta-stats) · [kmer-counter](https://github.com/Sakibpedia/kmer-counter) · [codon-usage](https://github.com/Sakibpedia/codon-usage)
- [orf-finder](https://github.com/Sakibpedia/orf-finder) · [protein-translate](https://github.com/Sakibpedia/protein-translate) · [fastq-qc](https://github.com/Sakibpedia/fastq-qc) · [primer-tm](https://github.com/Sakibpedia/primer-tm)
- [restriction-sites](https://github.com/Sakibpedia/restriction-sites) · [genome-n50](https://github.com/Sakibpedia/genome-n50) · [needleman-wunsch](https://github.com/Sakibpedia/needleman-wunsch) · [smith-waterman](https://github.com/Sakibpedia/smith-waterman)
- [cpg-islands](https://github.com/Sakibpedia/cpg-islands) · [snv-effect](https://github.com/Sakibpedia/snv-effect) · [phylo-distance](https://github.com/Sakibpedia/phylo-distance) · [crispr-guide](https://github.com/Sakibpedia/crispr-guide)
- [haplotype-majority](https://github.com/Sakibpedia/haplotype-majority) · [plasmid-cuts](https://github.com/Sakibpedia/plasmid-cuts) · [allele-frequency](https://github.com/Sakibpedia/allele-frequency) · [genome-diff](https://github.com/Sakibpedia/genome-diff)

## Screenshots and media

GC analysis cover:

![GC content](assets/gc-content.png)

CRISPR guide design cover:

![CRISPR guide](assets/crispr-guide.png)

Demo animation: [assets/demo.mp4](assets/demo.mp4)

All twenty cover images are in `assets/`.

## Built from current professional needs

Active projects in this space show where single-purpose tools fall short. `fastp` offers an all-in-one FASTQ preprocessor, `seqkit` provides a broad sequence toolkit, `Nextflow` supplies workflow orchestration and `GATK` handles production variant analysis. Recent issue threads in `vcftools` and `nf-core` still report compressed-input problems, and provenance is a recurring requirement in genomics data projects. A strong 2026 trend is genomics MCP servers (`genomics-mcp`, `folklore-mcp`, `plant-genomics-mcp`) that let AI research agents call analysis tools directly. Genome Lab answers these needs: transparent multi-format compressed inputs, hash-based audit trails, CSV export, named analysis panels and an MCP-style stdio interface.

## Architecture

```
CLI / web dashboard
        |
        v
  validation -> runner (timeout, subprocess, JSON parse)
        |
        v
  dist\bin\*.exe  (twenty Go programs, beside the application)
        |
        v
  JSON result -> CLI output / HTML report / dashboard table
```

The Python layer contains no bioinformatics logic of its own. It validates inputs, runs the audited Go programs and presents results consistently. That keeps the scientific code small and the application layer easy to change.

## Tests

```bat
python -m pytest -q
```

The suite checks the registry, validation, real execution of a bundled binary and HTML report generation.

## Scope and safety

These tools are analytical aids for sequences you are authorised to work with. They are not clinical decision software and do not replace validated pipelines for diagnostics or therapeutic design.

MIT licensed.
