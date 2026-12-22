# BioLang conformance

What [BioLang](https://biolang.dev) answers, compared with answers that do not come from BioLang. This
repository keeps the test data, the scripts and the results of each release. The page that explains them
is [biolang.dev/conformance](https://biolang.dev/conformance).

We run these tests ourselves. NIST certifies its reference values. It has not reviewed or certified
BioLang, and neither has anyone else.

| Folder | What it holds |
|---|---|
| `nist/data` | The 58 files of NIST's [Statistical Reference Datasets](https://www.itl.nist.gov/div898/strd/), unchanged, with checksums |
| `nist/nist.py` | Runs them through an installed `bl` and scores every result |
| `results/<version>` | The results of each release |
| `site` | Forwards conformance.biolang.dev to the page |

## Results

| Release | NIST | Everything else |
|---|---|---|
| 1.9.2 | [58 of 58 datasets](results/1.9.2) | [Python, R and the SDKs](results/1.9.2) |

## Run it yourself

[Install BioLang](https://biolang.dev/docs/getting-started/index.html), then, with Python 3.9 or later:

```sh
python nist/nist.py
```

It takes under a minute and writes `nist-results.json` and `nist-results.csv`. A result that differs from
ours is worth [reporting](https://github.com/oriclabs/biolang/issues).

## Planned

- File formats against the test files of htslib and bedtools.
- Variants against Genome in a Bottle.
- The same data through every SDK and the browser.

## Licence

The scripts are under the [MIT licence](LICENSE). NIST's files are works of the United States government
and are in the public domain there.
