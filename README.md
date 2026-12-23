# BioLang conformance

What [BioLang](https://biolang.dev) answers, compared with answers that do not come from BioLang. This
repository keeps the test data, the scripts and the results of each release. They are
published at [conformance.biolang.dev](https://conformance.biolang.dev).

We run these tests ourselves. NIST certifies its reference values. It has not reviewed or certified
BioLang, and neither has anyone else.

| Folder | What it holds |
|---|---|
| `nist/data` | The 58 files of NIST's [Statistical Reference Datasets](https://www.itl.nist.gov/div898/strd/), unchanged, with checksums |
| `nist/nist.py` | Runs them through an installed `bl` and scores every result |
| `nist/code` | One program for each dataset in BioLang, Python, R, JavaScript, .NET, Go, Dart and C, written by `nist/programs.py` |
| `nist/sdks.py` | Runs those programs with the published packages, the JavaScript ones in a browser too, and scores them |
| `rosalind/mask.py` | Masks our private Rosalind solutions for the site: the lines that do the work are hidden, the rest is shown |
| `formats` | File formats, intervals and a known human genome, against samtools, bcftools, bedtools and Biopython |
| `formats/validate.py` | Checks the official SAM, VCF and FASTQ files, valid and faulty, with `validate()`. For BioLang 1.10 and later |
| `formats/sdks.py` | Reads the same files with every published package and in a browser, with the programs in `formats/sdks` |
| `formats/test_harness.py` | Tests of the tests: damages results in every way it knows, and requires each one to fail |
| `results/<version>` | The results of each release |
| `site` | Builds conformance.biolang.dev from the results: `node site/build.mjs`. Results marked as a draft in their `summary.json` are left out, unless it is run with `--drafts` |
| `site/run-test.mjs` | Presses every Run button of the built site and compares what is printed with the results |

## Results

| Release | NIST | Everything else |
|---|---|---|
| 1.9.2 | [58 of 58 datasets](results/1.9.2) | [Python, R and the SDKs](results/1.9.2) |

Draft, not released: [1.10](results/1.10.0).

## Run it yourself

[Install BioLang](https://biolang.dev/docs/getting-started/index.html), then, with Python 3.9 or later:

```sh
python nist/nist.py
```

It takes under a minute and writes `nist-results.json` and `nist-results.csv`. A result that differs from
ours is worth [reporting](https://github.com/oriclabs/biolang/issues).

## Add a release

Run the workflows *NIST datasets*, *NIST datasets and files in every language* and the one for file formats with its version, put the files they make in `results/<version>`. Each other
suite is a file in `suites/` there, and `summary.json` lists what is not tested yet. The site gets a new
overview and keeps the old ones. For its Run buttons, add the npm package's hash to `site/packages.json`.
A version that is not released has a `draft` in `summary.json`, which names the engine commit and the version the
build prints. Remove it when the results are those of the release.

## Licence

The scripts are under the [MIT licence](LICENSE). NIST's files are works of the United States government
and are in the public domain there.
