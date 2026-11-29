# Research behind this release

Date: 2026-11-29. Sources are live project documentation and issue trackers, not guesswork.

## Similar active tools

| Project | What it establishes | Gap we addressed |
|---|---|---|
| [fastp](https://github.com/OpenGene/fastp) | All-in-one FASTQ QC, JSON + HTML reports, adapter detection, deduplication, batch mode | Our FASTQ tool reported only mean Phred; now it reports read-length distribution, read N50, Q20/Q30, GC, ambiguous bases, duplication and adapter-content candidates |
| fastp issues [#728](https://github.com/OpenGene/fastp/issues/728) and [#673](https://github.com/OpenGene/fastp/issues/673) (2026) | Adapter detection remains an active, difficult problem; ab-initio signals matter when adapters are unknown | Added `adapter_signal` plus the five most frequent 3' 12-mers with per-read percentages, so a contamination signal is visible before trimming decisions |
| [fastplong](https://github.com/OpenGene/fastplong) | Long-read QC: read-length distribution, cumulative yield, GC and mean-quality distributions, ONT run summaries | Added long-read-aware metrics to `fastq-qc` and an SVG timing chart in reports |
| [seqkit](https://github.com/shenwei356/seqkit) | 39 subcommands, gzip/xz/zstd/bzip2/lz4, reproducible sampling, `stats` with N50/Q20/Q30, `sum` checksums | Added `.gz`, `.bz2`, `.xz` input support, audit hashes, and a repeat-run benchmark command |
| seqkit issues [#593](https://github.com/shenwei356/seqkit/issues/593), [#565](https://github.com/shenwei356/seqkit/issues/565), [#386](https://github.com/shenwei356/seqkit/issues/386), [#518](https://github.com/shenwei356/seqkit/issues/518) (2024-2026) | Sampling behaviour and determinism are still confusing: `--number` counts, seeds and sample2 need documentation | Added a workbench `sample` command with one explicitly required mode (`--number` or `--fraction`), a mandatory seed, exact selected-record counts and a test proving determinism |
| [nf-core](https://nf-co.re/docs/usage/introduction/) | Standardised, modular, reproducible pipelines with shared configs and peer review | Added named analysis panels and provenance logs; benchmark provides repeatability evidence |
| seqkit issue [#610](https://github.com/shenwei356/seqkit/issues/610) (2026) | A damaged compressed file can be read with no error and exit 0 | Our runner now catches decompression failures (`OSError`, `EOFError`) and returns an explicit failed result instead of a traceback or empty output |
| fastp issues [#340](https://github.com/OpenGene/fastp/issues/340), [#516](https://github.com/OpenGene/fastp/issues/516), [#410](https://github.com/OpenGene/fastp/issues/410) | Malformed FASTQ (sequence/quality length mismatch, header-only reads) and non-zero exit codes are recurring user problems | Added a `validate` command that checks FASTA/FASTQ structure, reports precise line-numbered errors, and exits non-zero on invalid input |
| genomics MCP servers (`rewire-bio/genomics-mcp`, `folklore-mcp`, `plant-genomics-mcp`) | AI agents discovering and calling genomics tools over MCP | Added an MCP-style stdio interface exposing all 20 analyses |

## Current professional needs derived from the above

1. **Compressed inputs are mandatory.** Real data arrives `.gz`, `.bz2`, `.xz` (and increasingly zstd). Handled transparently.
2. **Reproducibility is a first-class requirement.** Input hashes, timestamps and tool versions must travel with results. Handled by the JSONL audit trail.
3. **Machine-readable and human-readable reports must coexist.** fastp ships both HTML and JSON; Genome Lab ships JSON, CSV, HTML and an SVG timing chart.
4. **Workflows, not just commands.** nf-core's standardisation shows the value of named panels; Genome Lab has `qc`, `assembly`, `variant`, `engineering`, `evolution`.
5. **AI-agent access.** 2026 sees a wave of genomics MCP servers; Genome Lab exposes the same tools over JSON-RPC stdio.
6. **Evidence of performance.** seqkit publishes benchmarks; Genome Lab has a `benchmark` command measuring all 20 tools across repeats.

## Deliberate non-goals

- No clinical claims. These are analytical aids, not validated diagnostic pipelines.
- No CRAM/BAM parsing: that requires htslib and would change the dependency model.
- No zstd/lz4 yet: Python's standard library does not include them, and adding a dependency would break the zero-dependency distribution. `.gz`, `.bz2`, `.xz` cover the common cases.

Copyright S M Nazmuz Sakib, sakibpedia@gmail.com.
