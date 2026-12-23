#!/usr/bin/env python3
"""Runs the programs of nist/code/ in every language with the published
BioLang packages, and scores what they print as nist.py does.

    python nist/sdks.py --version 1.9.2 --out nist-sdks [--only go,c]

Needs bl (BL), biolang for this Python and for R (RSCRIPT), node, go, dart,
dotnet and gcc, and the unpacked BioLang C library (BIOLANG_C_DIR). The npm,
Go, Dart and NuGet packages are installed into --work.
"""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import nist
from programs import ANOVA, LANGS, LM, NAMES, NLS
from sdks_common import EXE, WINDOWS, c_library, found, sh

HERE = Path(__file__).resolve().parent
NUMBER = re.compile(r"-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


def message(text):
    """The line of an error that says what went wrong."""
    text = re.sub(r"(?m)^\d{4}/\d\d/\d\d \d\d:\d\d:\d\d ", "", text)  # the time Go adds
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    return next((l for l in lines if "nls():" in l or re.match(r"\w*Error: ", l)), lines[-1] if lines else "")[:600]


class Printed(nist.Runner):
    """Stands in for nist.py's runner: gives the numbers a program printed."""

    def __init__(self, kind, name, output, error):
        super().__init__(None, str(HERE / "data"))
        self.kind, self.name, self.error = kind, name, error
        self.found = {}
        for line in output.splitlines():
            label = re.match(r"[A-Za-z ]*[A-Za-z]", line)
            if label:
                self.found.setdefault(label[0], []).append([float(x) for x in NUMBER.findall(line[label.end():])])

    def take(self, label):
        return self.found[label].pop(0)

    def run(self, _):
        try:
            if self.kind == "univ":
                return [self.take(l)[0] for l in ("mean", "standard deviation", "autocorrelation")], None
            if self.kind == "anova":
                return [self.take(l)[0] for l, _ in ANOVA], None
            if self.kind == "nls":
                return [self.take(NLS[0][0]), self.take(NLS[1][0]), self.take(NLS[2][0])[0]], None
            if self.name == "Norris":
                return [self.take("coefficients"), self.take("standard error of the slope"), self.take("R squared")[0], None], None
            return [self.take(LM[0][0]), self.take(LM[1][0]), self.take(LM[2][0])[0],
                    self.take(LM[3][0])[0] if LM[3][0] in self.found else None], None
        except (KeyError, IndexError):
            return None, self.error or "nothing printed"


def prepare(lang, work, version, names):
    """Installs the package and compiles; gives the command of a dataset."""
    code = work / "code"
    if lang == "biolang":
        return lambda n: [os.environ.get("BL", "bl"), "run", "biolang.bl"]
    if lang == "python":
        return lambda n: [sys.executable, "-X", "utf8", "python.py"]
    if lang == "r":
        return lambda n: [os.environ.get("RSCRIPT", "Rscript"), "r.R"]
    if lang == "javascript":
        (work / "package.json").write_text('{"private": true, "type": "module"}')
        sh("npm", "install", "--silent", f"biolang@{version}", cwd=work)
        return lambda n: ["node", "javascript.mjs"]
    if lang == "browser":  # the JavaScript programs, in a page
        (work / "package.json").write_text('{"private": true, "type": "module"}')
        sh("npm", "install", "--silent", f"biolang@{version}", "playwright", cwd=work)
        sh("npx", "playwright", "install", "chromium", cwd=work)
        answers = json.loads(sh("node", HERE / "browser.mjs", code, work, *names))
        return lambda n: subprocess.CompletedProcess([], bool(answers["results"][n]["error"]), answers["results"][n]["output"], answers["results"][n]["error"])
    if lang == "go":
        to = work / "go"
        for n in names:
            (to / n).mkdir(parents=True, exist_ok=True)
            shutil.copy(code / n / "go.go", to / n / "main.go")
        (to / "go.mod").write_text("module nist\n\ngo 1.22\n")
        sh("go", "get", f"github.com/oriclabs/biolang/sdk/go@v{version}", cwd=to)
        sh("go", "mod", "tidy", cwd=to)
        (to / "bin").mkdir(exist_ok=True)
        sh("go", "build", "-o", str(to / "bin") + os.sep, "./...", cwd=to)
        return lambda n: [to / "bin" / (n + EXE)]
    if lang == "dart":
        to = work / "dart"
        to.mkdir(exist_ok=True)
        (to / "pubspec.yaml").write_text(f"name: nist\npublish_to: none\nenvironment:\n  sdk: ^3.6.0\ndependencies:\n  biolang: {version}\n")
        sh("dart", "pub", "get", cwd=to)
        # One program that starts the dataset's own, so the package's library is built in once.
        (to / "bin").mkdir(exist_ok=True)
        (to / "bin" / "nist.dart").write_text("".join(f"import '../../code/{n}/dart.dart' as p{i};\n" for i, n in enumerate(names))
                                              + "\nvoid main(List<String> name) => ({\n" + "".join(f"  '{n}': p{i}.main,\n" for i, n in enumerate(names)) + "}[name.single]!)();\n")
        sh("dart", "build", "cli", "-o", "out", cwd=to)
        program = next((to / "out").rglob("nist" + EXE))
        return lambda n: [program, n]
    if lang == "c":
        to = work / "c"
        to.mkdir(exist_ok=True)
        include, library = c_library()
        flags = ["-O2", f"-I{HERE / 'c'}", f"-I{include}"]
        for f in ("json", "sample"):
            sh("gcc", *flags, "-c", HERE / "c" / f"{f}.c", "-o", to / f"{f}.o")
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda n: sh("gcc", *flags, code / n / "c.c", to / "sample.o", to / "json.o", library, "-lm", f"-Wl,-rpath,{library.parent}", "-o", to / (n + EXE)), names))
        if WINDOWS:
            shutil.copy(library, to)
        return lambda n: [to / (n + EXE)]
    to = work / "dotnet"
    to.mkdir(exist_ok=True)
    (to / "nist.csproj").write_text(f"""<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings><Nullable>enable</Nullable>
    <EnableDefaultCompileItems>false</EnableDefaultCompileItems><AssemblyName>$(Dataset)</AssemblyName><OutDir>out/</OutDir>
  </PropertyGroup>
  <ItemGroup><Compile Include="../code/$(Dataset)/dotnet.cs" /><PackageReference Include="BioLang" Version="[{version}]" /></ItemGroup>
  <Target Name="Each"><ItemGroup><One Include="{";".join(names)}" /></ItemGroup>
    <MSBuild Projects="$(MSBuildProjectFullPath)" Targets="Build" Properties="Dataset=%(One.Identity);IntermediateOutputPath=obj/%(One.Identity)/" /></Target>
</Project>""")
    sh("dotnet", "restore", "-v", "q", "-p:Dataset=nist", cwd=to)
    sh("dotnet", "msbuild", "nist.csproj", "-t:Each", "-nologo", "-v:q", "-p:Dataset=nist", cwd=to)
    return lambda n: ["dotnet", to / "out" / f"{n}.dll"]


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--version", required=True)
    ask.add_argument("--only", default=",".join([*LANGS, "browser"]))
    ask.add_argument("--work", default="nist-work")
    ask.add_argument("--out", default="nist-sdks")
    ask.add_argument("--compare", help="recorded results: succeeds when these are the same")
    options = ask.parse_args()
    if set(options.only.split(",")) - {*LANGS, "browser"}:
        ask.error(f"--only takes {', '.join([*LANGS, 'browser'])}")
    work = Path(options.work).resolve()
    shutil.copytree(HERE / "code", work / "code", dirs_exist_ok=True)
    datasets = [(suite, kind, check, name) for suite, kind, check, names in nist.SUITES for name in names]
    names = [d[3] for d in datasets]
    env = {**os.environ, "BIOLANG_NO_UPDATE_CHECK": "1"}
    recorded = json.loads(Path(options.compare).read_text(encoding="utf-8")) if options.compare else None
    report, printed, bad = {}, {}, 0
    for lang in options.only.split(","):
        began = time.time()
        command = prepare(lang, work, options.version, names)
        ready = time.time()

        def one(job):
            suite, kind, check, name = job
            at = work / "code" / name
            line = command(name)
            if isinstance(line, subprocess.CompletedProcess):
                done = line
            else:
                line = [found(str(line[0])), *map(str, line[1:])]
                done = subprocess.run(line, cwd=at, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
            refused = name in nist.REFUSED
            said = message(done.stderr) if done.returncode else ""
            printed.setdefault(lang, {})[name] = "\n".join([*done.stdout.strip().splitlines(), *([said] if said else [])])
            if bool(done.returncode) != refused:
                return [nist.failed("program", message(done.stderr) or "should have stopped with an error")]
            return check(Printed(kind, name, done.stdout, message(done.stderr)), name)[2]

        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(one, datasets))
        printed[lang] = {n: printed[lang][n] for n in names}
        report[lang] = {d[3]: r for d, r in zip(datasets, results)}
        failures = [(n, c) for n, r in report[lang].items() for c in r if c["status"] == "fail"]
        bad += len(failures)
        passed = sum(all(c["status"] != "fail" for c in r) for r in results)
        print(f"{NAMES.get(lang, "Browser")}: {passed} of {len(names)} datasets ({ready - began:.0f} s to prepare, {time.time() - ready:.0f} s to run)", flush=True)
        for f in failures[:5]:
            print("  FAIL", *f)
    system = {"Darwin": "macOS"}.get(platform.system(), platform.system())
    with open(options.out + ".json", "w", encoding="utf-8", newline="\n") as f:
        json.dump({"biolang": options.version, "system": system, "languages": report, "printed": printed}, f, indent=1)
        f.write("\n")
    if recorded:  # the last digits depend on the machine's mathematical functions
        different = [f"{NAMES.get(lang, "Browser")}, {n}, {c['quantity']}: {c['got']} ({c['status']}), recorded {r['got']} ({r['status']})"
                     for lang, results in report.items() for n, checks in results.items()
                     for c, r in zip(checks, recorded["languages"][lang][n], strict=True)
                     if c["status"] != r["status"] or c["quantity"] != r["quantity"]
                     or (c["got"] is not None and c["certified"] == r["certified"] and r["required"] is not None and nist.digits(c["got"], r["got"], 15) < min(6, r["required"]))]
        print("\n".join(different) or "As recorded: the same passes and failures, and the same values to 6 digits or the pass mark.")
        return bool(different)
    return bad > 0


if __name__ == "__main__":
    sys.exit(main())
