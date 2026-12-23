#!/usr/bin/env python3
"""Reads the files of formats.py through every published BioLang package and
compares them in the same way.

    python formats/sdks.py --version 1.9.2 --out formats-sdks [--only go,c]

Needs what nist/sdks.py needs, Biopython, and jsonlite for R. The programs are
in formats/sdks/.
"""
import argparse
import csv
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "nist")]
import formats
from sdks_common import EXE, WINDOWS, c_library, found, sh

LANGS = ["python", "r", "javascript", "browser", "dotnet", "go", "dart", "c"]
SAM = ["qname", "flag", "rname", "pos", "mapq", "cigar", "rnext", "pnext", "tlen", "seq", "qual"]
COLUMNS = {"sam": SAM, "bam": SAM, "cram": SAM, "fasta": ["id", "description", "seq"], "fastq": ["id", "description", "seq", "quality"]}


def prepare(lang, work, version, cache):
    """Installs the package, compiles the program into `work`, gives its command."""
    here = HERE / "sdks"
    shutil.copy(here / "variants.bl", work)
    if lang == "python":
        shutil.copy(here / "read.py", work)
        return [sys.executable, "-X", "utf8", "read.py"]
    if lang == "r":
        shutil.copy(here / "read.R", work)
        return [found(os.environ.get("RSCRIPT", "Rscript")), "read.R"]
    if lang in ("javascript", "browser"):
        for f in ("read.mjs", "rows.mjs", "browser.mjs"):
            shutil.copy(here / f, work)
        (work / "package.json").write_text('{"private": true, "type": "module"}')
        sh("npm", "install", "--silent", f"biolang@{version}", *(["playwright"] if lang == "browser" else []), cwd=work)
        if lang == "browser":
            sh("npx", "playwright", "install", "chromium", cwd=work)
            return [found("node"), "browser.mjs", str(cache)]
        return [found("node"), "read.mjs"]
    if lang == "go":
        shutil.copy(here / "read.go", work / "main.go")
        (work / "go.mod").write_text("module read\n\ngo 1.22\n")
        sh("go", "get", f"github.com/oriclabs/biolang/sdk/go@v{version}", cwd=work)
        sh("go", "mod", "tidy", cwd=work)
        sh("go", "build", "-o", "read" + EXE, ".", cwd=work)
        return [str(work / ("read" + EXE))]
    if lang == "dart":
        (work / "bin").mkdir()
        shutil.copy(here / "read.dart", work / "bin")
        (work / "pubspec.yaml").write_text(f"name: read\npublish_to: none\nenvironment:\n  sdk: ^3.6.0\ndependencies:\n  biolang: {version}\n")
        sh("dart", "pub", "get", cwd=work)
        sh("dart", "build", "cli", "-o", "out", cwd=work)
        return [str(next((work / "out").rglob("read" + EXE)))]
    if lang == "c":
        include, library = c_library()
        helpers = HERE.parent / "nist" / "c"
        sh("gcc", "-O2", f"-I{helpers}", f"-I{include}", here / "read.c", helpers / "sample.c", helpers / "json.c", library, "-lm", f"-Wl,-rpath,{library.parent}", "-o", work / ("read" + EXE))
        if WINDOWS:
            shutil.copy(library, work)
        return [str(work / ("read" + EXE))]
    shutil.copy(here / "read.cs", work)
    (work / "read.csproj").write_text(f"""<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings><Nullable>enable</Nullable></PropertyGroup>
  <ItemGroup><PackageReference Include="BioLang" Version="[{version}]" /></ItemGroup>
</Project>""")
    sh("dotnet", "build", "-v", "q", "-nologo", "-o", "out", cwd=work)
    return [found("dotnet"), str(work / "out" / "read.dll")]


def plain(x):
    """A sequence written as {"$dna": "ACGT"} and a wrapped record as what they hold."""
    if isinstance(x, dict):
        if len(x) == 1 and next(iter(x)) in ("$dna", "$rna", "$protein", "$record", "$map", "$float"):
            return plain(next(iter(x.values())))
        return {k: plain(v) for k, v in x.items()}
    return [plain(v) for v in x] if isinstance(x, list) else x


def whole(x):
    """1.0 as 1. Anything that is not a whole number stays as it is, and fails."""
    return int(x) if isinstance(x, float) and x.is_integer() else x


def as_rows(kind, d):
    """The rows formats.py expects, from the table or list a program saved."""
    rows = d["rows"]
    if isinstance(rows, dict):
        rows = rows.get("$table", rows)
        if "by_column" in rows:  # R: a data frame is a list of columns
            rows["rows"] = [list(r) for r in zip(*rows["by_column"], strict=True)]
        at = [rows["columns"].index(c) for c in COLUMNS[kind]] if rows["rows"] else []
        rows = [[r[i] for i in at] for r in rows["rows"]]
    rows = plain(rows)
    if not isinstance(rows, list):
        return {"rows": rows}
    if kind == "vcf":  # an empty INFO is a list in R, and a missing quality has no text
        rows = [[*r[:7], {} if r[7] == [] else r[7], *r[8:]] if isinstance(r, list) and len(r) > 7 else r for r in rows]
    elif kind in ("sam", "bam", "cram"):  # numbers are whole in every language
        rows = [[whole(x) if i in formats.INTS else x for i, x in enumerate(r)] if isinstance(r, list) else r for r in rows]
    return {"rows": rows}


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--version", required=True)
    ask.add_argument("--only", default=",".join(LANGS))
    ask.add_argument("--work", default="formats-work")
    ask.add_argument("--out", default="formats-sdks")
    ask.add_argument("--cache", default=str(Path.home() / ".cache/biolang-conformance"))
    ask.add_argument("--compare", help="recorded results: succeeds when these are the same")
    a = ask.parse_args()
    if set(a.only.split(",")) - set(LANGS):
        ask.error(f"--only takes {', '.join(LANGS)}")
    cache = Path(a.cache).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    todo = list(formats.jobs(formats.fetch("hts-specs", cache), formats.fetch("biopython", cache)))
    recorded = json.loads((HERE / "expected.json").read_text())
    langs, table = a.only.split(","), [[k.upper(), n, "valid" if v else "invalid"] for k, _, v, n, _ in todo]
    for lang in langs:
        work = Path(a.work).resolve() / lang
        formats.new_folder(work)
        began = time.time()
        command = prepare(lang, work, a.version, cache)
        ready = time.time()
        formats.read_all(command, todo, work)
        good = 0
        for i, (kind, path, valid, name, _) in enumerate(todo):
            d = json.loads((work / f"{i}.json").read_text(encoding="utf-8", errors="surrogateescape"))
            result, note = formats.judge(as_rows(kind, d) if "rows" in d else d, kind, path, valid, name, recorded)
            good += result == "pass"
            table[i] += [result, note]
        print(f"{lang}: {good} of {sum(t[2] for t in todo)} valid files ({ready - began:.0f} s to prepare, {time.time() - ready:.0f} s to run)", flush=True)
    with open(a.out + ".csv", "w", newline="", encoding="utf-8", errors="replace") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(["format", "file", "file_is", *(x for l in langs for x in (l, f"{l}_note"))])
        w.writerows(table)
    if a.compare:
        with open(a.compare, encoding="utf-8", newline="") as h:
            before = {(r["format"], r["file"]): r for r in csv.DictReader(h)}
        if set(before) != {(r[0], r[1]) for r in table}:
            raise SystemExit(f"{a.compare} is not about the same files")
        different = [f"{r[0]} {r[1]}, {l}: {r[3 + 2 * i]}, recorded {before[r[0], r[1]][l]}" for r in table for i, l in enumerate(langs) if r[3 + 2 * i] != before[r[0], r[1]][l]]
        print("\n".join(different) or "As recorded.")
        return bool(different)


if __name__ == "__main__":
    sys.exit(main())
