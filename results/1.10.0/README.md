# BioLang 1.10 (draft)

**Draft: BioLang 1.10 is not released.** These are results of a build from engine commit `bc764e05`, run on
Windows (x86-64) on 24 December 2026. The build still prints the version 1.9.2. The results can change before
the release and are not on the published site: `node site/build.mjs folder --drafts` builds their pages.

| What | Compared with | Agree | Evidence |
|---|---|---|---|
| NIST Statistical Reference Datasets | Certified values | 58 of 58 datasets | [CSV](nist-windows-x86_64.csv), [JSON](nist-windows-x86_64.json) |
| SAM, BAM and CRAM files | The files' own SAM text, and samtools | 153 of 153 valid files | [CSV](formats-windows-x86_64.csv) |
| VCF files | The files' own text | 76 of 76 valid files | The same CSV |
| FASTA and FASTQ files | Biopython | 57 of 57 valid files | The same CSV |
| Files checked against the specification | What the test sets say of each file | 923 of 932 files | [CSV](validate-windows-x86_64.csv) |
| BED and GFF intervals | bedtools | 81 of 81 tests | [CSV](intervals-windows-x86_64.csv) |
| Variants of a known human genome | bcftools and bedtools | 180 of 180 numbers | [CSV](genome-windows-x86_64.csv) |

**Not measured:** Linux, macOS and ARM64; the packages for Python, R, JavaScript, .NET, Go, Dart and C, and the
browser; the Rosalind problems; the samples, documentation examples, one-line answers and analysis tasks.
Nothing here is copied from 1.9.2.

**Options.** Some results use options that 1.9.2 does not have, and differ without them: `{case: "keep"}` for
FASTA and FASTQ, `{distance: "bedtools"}` for `bed_closest`, the sizes of the chromosomes for `flank`, and
`{indels: "bcftools"}` for `variant_stats`.

**Intervals.** 198 of bedtools' 279 tests are not run. 48 of the 81 that are run were not run on 1.9.2: they take
a filter, a count or a run for each strand around a function. The released 1.9.2 passes these 48 too
([its results](intervals-1.9.2-same-tests-windows-x86_64.csv), made with `intervals.py --more`), so they are not
a change in BioLang.

**`validate()`** refuses 729 of the 737 faulty files and accepts 194 of the 195 valid ones. For each of the nine
others, `formats/validate.py` gives the reason: seven faulty files break no rule in the text of the specification, one has
the same header line as a valid file, and the valid file that is refused has positions out of order, for which
other files of the set must be refused.
