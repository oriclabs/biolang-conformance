#!/usr/bin/env python3
"""Writes results/<version>/rosalind-masked.json from the private solutions.

    python rosalind/mask.py <private repository> <commit that ran> <version>

Rosalind asks that solutions stay private. A line is shown only when it is one
of the forms below. Every other line is masked, comments included, and a run of
masked lines becomes one bar with their number:
  - the first line, with the problem's name, and the problem's address
  - the input at the top: `let name = <plain value>`, up to the first other line,
    for the names in NAMES, which say nothing about the method
  - a line that prints "Result:", "Expected:" or "Sample:", or compares the result
"""
import csv, hashlib, io, json, re, subprocess, sys, zipfile
from pathlib import Path

BAR = "\u2588" * 24
STRING = r'(?:dna|rna|protein)?"(?:[^"\\{]|\\.)*"'
VALUE = rf"(?:{STRING}|-?\d+(?:\.\d+)?)"
NAMES = """a alphabet b characters counts couples date_from date_to dna_seq expected_protein first_string freqs from_order g gap
gap_extend gap_open gap_penalty gc_contents gc_fraction genus homozygous_recessive ids inversions k m match_score minimum modulus
motif n newick offspring_per_couple p patterns penalty permutation pre_mrna probabilities protein_string proteins q queries reads
rna_string s s1 s2 second_string seq1 seq2 sequence sequences spectrum strings t taxa text threshold to_order""".split()
INPUT = re.compile(rf"let (?:{'|'.join(NAMES)}) = (?:{VALUE}|\[\s*{VALUE}(?:\s*,\s*{VALUE})*\s*,?\s*\])$")
# No brackets, "=" or arrows in the words: a few programs explain the answer there.
PRINT = re.compile(r'println\("(?:\\n)?(?:Result|Expected|Sample)(?: output)?:[^"\\(={]*"(?: \+ (?:result|str\(result\)))?\)$')
CHECK = re.compile(rf"assert result == {VALUE}(?:, {STRING}(?: \+ (?:result|str\(result\)))?)?$")


def shown(line, i, top):
    """The line when it may be shown, "" for an empty one, None to mask it."""
    s = line.strip()
    if not s:
        return ""
    if i == 0 and s.startswith("# Rosalind: ") or re.fullmatch(r"# https://rosalind\.info/problems/\w+/?", s):
        return s
    if len(s) > 400:
        return None
    if top and line == s and INPUT.fullmatch(s):
        return s
    if PRINT.fullmatch(s) and len(re.findall(r"\b[a-z]{2,}\b", s)) < 5 and "\u2014" not in s:  # an answer, not a sentence
        return line.rstrip()
    return line.rstrip() if CHECK.fullmatch(s) else None


def mask(text):
    out, run, top, masked = [], 0, True, 0
    for i, line in enumerate([*text.replace("\r\n", "\n").rstrip("\n").split("\n"), "END"]):
        keep = None if line != "END" else "END"
        keep = keep or shown(line, i, top)
        if keep is None:
            run += 1
            masked += 1
            top = top and line.startswith("#")
            continue
        if run and keep == "":
            continue  # an empty line within a masked part
        if run:
            out += ["" if out and out[-1] else None, f"{BAR} {run} line{'s' * (run > 1)} masked", ""]
            run = 0
        out.append(keep)
    text = "\n".join(x for x in out[:-1] if x is not None)
    return re.sub(r"\n{3,}", "\n\n", text).strip(), masked


def main(private, commit, version):
    folder = Path(__file__).resolve().parent.parent / "results" / version
    ran = {(r["track"], r["problem"]) for r in csv.DictReader(open(folder / "rosalind.csv", encoding="utf-8"))}
    found = {}
    files = zipfile.ZipFile(io.BytesIO(subprocess.run(["git", "-C", private, "archive", "--format=zip", commit], capture_output=True, check=True).stdout))
    for track in sorted({t for t, _ in ran}):
        folder_of = {"Algorithmic Heights": "algorithmic-heights", "Armory": "armory", "Bioinformatics Stronghold": "stronghold", "Textbook Track": "textbook"}[track]
        for f in sorted(Path(n) for n in files.namelist() if re.fullmatch(rf"rosalind-{folder_of}/examples/\w+\.bl", n)):
            if (track, f.stem.upper()) not in ran:
                print("not in the results:", track, f.name)
                continue
            data = files.read(f.as_posix())
            text, masked = mask(data.decode("utf-8"))
            if not masked:
                raise SystemExit(f"{f}: nothing was masked")
            found[f"{track}/{f.stem.upper()}"] = {"sha256": hashlib.sha256(data).hexdigest(), "masked": masked, "code": text}
    missing = ran - {tuple(k.split("/")) for k in found}
    print(len(found), "programs; no program for", [m[1] for m in missing] or "none")
    (folder / "rosalind-masked.json").write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


main(*sys.argv[1:])
