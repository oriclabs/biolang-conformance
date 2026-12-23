# BioLang 1.9.2

| What | Compared with | Agree | Evidence |
|---|---|---|---|
| NIST Statistical Reference Datasets | Certified values | 58 of 58 datasets | Linux [CSV](nist-linux-x86_64.csv), [JSON](nist-linux-x86_64.json); Windows [CSV](nist-windows-x86_64.csv), [JSON](nist-windows-x86_64.json) |
| NIST datasets in every language | Certified values | 516 of 522 programs | [Programs](../../nist/code); Linux [JSON](nist-sdks-linux-x86_64.json), Windows [JSON](nist-sdks-windows-x86_64.json) |
| Documentation examples | Python and R code | 200 of 201 with each | [Log](release-run-50069917503.txt) |
| One-line answers | Biopython / Bioconductor | 94 of 94 / 92 of 92 | The same log |
| Analysis tasks through 5 SDKs | Biopython or Bioconductor | 14 of 14 in each | The same log |
| Samples in every language | Biopython and Bioconductor | 359 of 359 runs | [Every sample](https://biolang.dev/docs/examples/sdk-validation.html) |
| Rosalind problems through the SDKs | Rosalind's published sample answers | 389 of 390 programs | [Masked programs](rosalind-masked.json) |
| Rosalind problems in JavaScript | Rosalind's published sample answers | 276 of 277 programs | [Masked programs](rosalind-masked.json) |
| Rosalind problems | Rosalind's published sample answers | 275 of 275 answers; 278 problems run | [Every problem](rosalind.csv) |
| SAM, BAM and CRAM files | The files' own SAM text, and samtools | 145 of 153 valid files | Linux [CSV](formats-linux-x86_64.csv), Windows [CSV](formats-windows-x86_64.csv) |
| VCF files | The files' own text | 76 of 76 valid files | Linux [CSV](formats-linux-x86_64.csv), Windows [CSV](formats-windows-x86_64.csv) |
| The same files through every SDK and the browser | The files' own text, samtools and Biopython | 1966 of 2288 readings | Linux [CSV](formats-sdks-linux-x86_64.csv), Windows [CSV](formats-sdks-windows-x86_64.csv) |
| FASTA and FASTQ files | Biopython | 40 of 57 valid files | Linux [CSV](formats-linux-x86_64.csv), Windows [CSV](formats-windows-x86_64.csv) |
| BED and GFF intervals | bedtools | 25 of 33 tests | Linux [CSV](intervals-linux-x86_64.csv), Windows [CSV](intervals-windows-x86_64.csv) |
| Variants of a known human genome | bcftools and bedtools | 164 of 180 numbers | Linux [CSV](genome-linux-x86_64.csv), Windows [CSV](genome-windows-x86_64.csv) |

**The example that failed** gave its records a `header`, but `write_fasta` needs an `id`. BioLang stopped with
an error that says so. The mistake was in the language book's example.

**Two fits are refused.** From NIST's far starting point, BoxBOD leads to a flat region and MGH10 finds no
minimum. `nls` returns an error, not a wrong fit. It solves both from the near one.

**The log** is of the release's [workflow run](https://github.com/oriclabs/biolang/actions/runs/50069917503) of
17 December 2026, on Linux, with BioLang built from the release. GitHub deletes logs after a time, so the part
with the results is kept here. Two of the 45 samples have no outside reference: there the ways of running
BioLang are compared with each other.
