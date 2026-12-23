"""Checks the official SAM, VCF and FASTQ test files with BioLang's validate(),
which must find every valid file valid and a fault in every other one.

  python formats/validate.py --bl path/to/bl --out validate-linux-x86_64

Needs BioLang 1.10 or later and no other tool: the test sets say themselves
which files are valid. formats.py tests the readers, which are not there to
judge a file. The result is "pass" when validate() agrees with the test set,
and the note gives the first fault it found.
"""
import argparse, csv, json, os, shutil, subprocess, tempfile
from collections import Counter
from pathlib import Path

import formats

HERE = Path(__file__).resolve().parent
KINDS = ("sam", "vcf", "fastq")
# Where BioLang follows the text of the specification and the test set does not.
KNOWN = {
    "vcf/4.3/failed/failed_body_chrom_001.vcf": "VCF 4.3 allows a colon in the name of a contig since 2019.",
    "vcf/4.3/failed/failed_body_chrom_004.vcf": "VCF 4.3 allows an asterisk in the name of a contig since 2019.",
    "vcf/4.3/failed/failed_meta_contig_003.vcf": "VCF 4.3 allows an asterisk in the name of a contig since 2019.",
    "vcf/4.1/failed/failed_meta_pedigree_001.vcf": "The specification has no rule against a colon in this value.",
    "vcf/4.2/failed/failed_meta_pedigree_001.vcf": "The specification has no rule against a colon in this value.",
    "vcf/4.3/failed/failed_meta_pedigree_001.vcf": "The specification has no rule against a colon in this value.",
    "vcf/4.3/failed/failed_meta_sample_003.vcf": "The specification has no rule against an asterisk in the ID of a sample.",
    "sam/failed/hdr.HD3.sam": "A file with the same header line is among the valid ones.",
    "vcf/4.5/passed/zero_length_LAA.vcf": "Its positions are not in order, for which files of the 4.1 to 4.3 sets must be refused.",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bl", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default=str(Path.home() / ".cache/biolang-conformance"))
    a = ap.parse_args()
    cache = Path(a.cache).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    todo = [j for j in formats.jobs(formats.fetch("hts-specs", cache), formats.fetch("biopython", cache)) if j[0] in KINDS]
    work = Path(tempfile.mkdtemp())
    shutil.copy(HERE / "validate.bl", work)
    (work / "jobs.txt").write_text("\n".join(f"{j[1].as_posix()}\t{i}.json" for i, j in enumerate(todo)), encoding="utf-8", newline="\n")
    r = subprocess.run([a.bl, "run", "validate.bl"], cwd=work, env={**os.environ, "BIOLANG_NO_UPDATE_CHECK": "1"}, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    if r.returncode:
        raise SystemExit(r.stdout + r.stderr)
    rows = []
    for i, (kind, path, valid, name, _) in enumerate(todo):
        rows.append([kind.upper(), name, "valid" if valid else "invalid", *judge(json.loads((work / f"{i}.json").read_text(encoding="utf-8")), valid, name)])
    unknown = set(KNOWN) - {r[1] for r in rows if r[3] == "known difference"}
    if unknown:
        raise SystemExit(f"listed as known differences, but there is none: {sorted(unknown)}")
    with open(a.out + ".csv", "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(["format", "file", "file_is", "result", "note"])
        w.writerows(rows)
    c = Counter((r[0], r[2], r[3]) for r in rows)
    for k in sorted(c):
        print(*k, c[k])


def judge(d, valid, name):
    """The result and its note. A run that failed is not a fault that was found."""
    if "error" in d:
        return "fail", d["error"][:300]
    if type(d.get("valid")) is not bool or not isinstance(d.get("errors"), list) or d["valid"] != (not d["errors"]):
        return "fail", "validate() gave no clear answer"
    fault = " ".join(str(d["errors"][0]).split())[:300] if d["errors"] else ""
    if d["valid"] == valid:
        return "pass", fault
    return ("known difference", KNOWN[name]) if name in KNOWN else ("fail", fault or "found no fault")


if __name__ == "__main__":
    main()
