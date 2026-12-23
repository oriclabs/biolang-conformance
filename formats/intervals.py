"""Runs bedtools' own tests of its interval commands with a released `bl`.

  python formats/intervals.py --bl path/to/bl --out intervals-linux-x86_64

Each test in bedtools' scripts is a command and the output it must give. Those
whose command BioLang has a function for are run and compared; the others are
listed with the reason. From BioLang 1.10 on, more options are tried: those that
need no more than a filter or a count of the rows a function returns, or the
function once for each strand (SHORT). Needs only Python. The tests are downloaded at the
commit of bedtools 2.31.1.
"""
import argparse, csv, json, os, re, shlex, shutil, subprocess, tempfile
from collections import Counter
from pathlib import Path

import formats

formats.SOURCES["bedtools2"] = ("arq5x/bedtools2", "705ccfdf2c9a77d71560c8adcece0663c2f5e18e", "test/")
COMMANDS = ["intersect", "subtract", "merge", "closest", "flank", "genomecov"]
HERE = Path(__file__).resolve().parent
BED = ["chrom", "start", "end", "name", "score", "strand", "thick_start", "thick_end", "item_rgb", "block_count", "block_sizes", "block_starts"]


def tests(folder, command):
    """(test name, command line, expected output), read from the test script."""
    script = (folder / f"test-{command}.sh").read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    # A test is everything from its name to the check of its output.
    for m in re.finditer(r'^ *echo (?:-e )?"\s*([\w.-]+?)\.\.\.(?:\\c)?"\n(.*?)^\s*check ', script, re.M | re.S):
        body = m[2]
        want = re.search(r'^\s*echo\s*(?:-e\s*)?\\?\n?"((?:[^"\\]|\\.)*)"\s*>\s*exp', body, re.M)
        text = want[1] if want else "" if re.search(r"^\s*touch exp", body, re.M) else None
        lines = [l.strip() for l in body.split("\n") if "$BT" in l]
        if text is None and re.search(r'^\s*echo -n "" > exp$', body, re.M):
            text = ""
        yield m[1], lines[0] if len(lines) == 1 else " ; ".join(lines), text


# Options that take a few lines of BioLang around one function. Each lists the
# options it allows; a value is the least share of an interval that is covered.
NOTE = "a function and a few lines"
SHORT = {"intersect": {"-c", "-u", "-wa", "-wb", "-wo", "-wao", "-s", "-S", "-f", "-F", "-r", "-e"},
         "subtract": {"-A", "-s", "-S", "-f"}, "merge": {"-s", "-S", "-d"}, "closest": {"-s", "-S"}}


def short(command, flags):
    """The operation and its options for the runner, or None."""
    k = set(flags)
    if not k or not k <= SHORT.get(command, set()):
        return None
    o = {"strand": "same" if "-s" in k else "other" if "-S" in k else ""}
    if command in ("intersect", "subtract"):
        o["a"] = float(flags["-f"][0]) if "-f" in k else 0
        o["b"] = float(flags["-F"][0]) if "-F" in k else o["a"] if "-r" in k else 0
        o["either"] = "-e" in k
    if command == "intersect":
        shape = k & {"-c", "-u", "-wa", "-wb", "-wo", "-wao"}
        for flag, op in (({"-c"}, "count"), ({"-u"}, "once"), (set(), "clip"), ({"-wa", "-wb"}, "wab"), ({"-wo"}, "wo"), ({"-wao"}, "wao")):
            if shape == flag:
                return "overlaps-" + op, o
        return None
    if command == "subtract":
        if "-A" in k:
            return "overlaps-none", o
        return ("strands-subtract", o) if "-f" not in k else None  # which part of b counts depends on each row of a
    if command == "merge":
        if "-S" in k:
            o["strand"] = flags["-S"][0]
        return ("strands-merge", o) if o["strand"] else None
    return "strands-closest", o


def translate(command, line, more=False):
    """The BioLang operation of a command line, or why there is none. With more,
    also the options in SHORT."""
    m = re.fullmatch(r"\$BT (\w+) ([^|>;&]*?)\s*>\s*obs\s*", line)
    if not m:
        return None, "reads from a pipe, or tests an error message"
    try:
        words = shlex.split(m[2])
    except ValueError:
        return None, "not one plain command"
    options, key = {}, None
    for w in words:
        if re.match(r"-[A-Za-z]", w):
            key = w
            options[key] = []
        elif key:
            options[key].append(w)
    files = {k: options.pop(k, []) for k in ("-a", "-b", "-i", "-g") if not (command == "flank" and k == "-b")}
    options.pop("-sorted", None)
    if any(len(v) > 1 for v in files.values()):
        return None, "several files at once"
    f = {k: v[0] for k, v in files.items() if v}
    named = [f[k] for k in ("-a", "-b", "-i") if k in f]
    if any(not n.endswith((".bed", ".gff")) for n in named):
        return None, "reads BAM, VCF or a compressed file here"
    flags = {k: tuple(v) for k, v in options.items()}
    a, b = f.get("-a") or f.get("-i"), f.get("-b", "-")
    plain = {("intersect", ()): "intersect", ("intersect", ("-v",)): "intersect-v",
             ("intersect", ("-wa",)): "intersect-wa", ("intersect", ("-wa", "-wb")): "intersect-wab", ("intersect", ("-wo",)): "intersect-wo", ("subtract", ()): "subtract", ("subtract", ("-A",)): "subtract-A",
             ("merge", ()): "merge", ("closest", ("-d",)): "closest-d", ("genomecov", ("-bg",)): "genomecov-bg"}
    op = plain.get((command, tuple(sorted(flags))))
    n = 0
    if command == "merge" and set(flags) == {"-d"}:
        op, n = "merge", int(flags["-d"][0])
    if command == "flank":
        num = {k: int(v[0]) for k, v in flags.items() if k in ("-b", "-l", "-r")}
        strand = "-s" in flags
        if set(flags) <= {"-b", "-s"} and "-b" in num:
            op, n = "flank", num["-b"]
        elif set(flags) <= {"-l", "-r", "-s"} and len(num) == 2:
            l, r = num["-l"], num["-r"]
            op, n = ("flank", l) if l == r else ("flank-5" if strand else "flank-left", l) if r == 0 else ("flank-3" if strand else "flank-right", r) if l == 0 else (None, 0)
    if not op and more and (found := short(command, flags)):
        op, o = found
        return (op, a, b, int(flags.get("-d", ["0"])[0]), "-", json.dumps(o)), None
    if not op:
        return None, "no function for " + (" ".join(sorted(flags)) or "it")
    return (op, a, b, n, f.get("-g", "-")), None


def table(op, rows, want):
    """BioLang's rows with the columns bedtools prints."""
    width = max((len(w) for w in want), default=3)
    out = []
    for r in rows:
        if op in ("intersect", "overlaps-clip"):
            row = [r["chrom"], r["overlap_start"], r["overlap_end"], *[r.get(k) for k in ("name", "score", "strand")]]
        elif op in ("overlaps-count", "overlaps-once"):
            row = [r[k] for k in BED[:6] if k in r] + ([r["n"]] if op == "overlaps-count" else [])
        elif op == "intersect-wa":
            row = [r[k] for k in BED if k in r]
        elif op in ("intersect-wab", "intersect-wo", "overlaps-wab", "overlaps-wo", "overlaps-wao"):
            row = [r[k] for k in ("chrom", "start", "end", "name", "score", "strand", "b_chrom", "b_start", "b_end", "b_name", "b_score", "b_strand") if k in r]
            row += [r["overlap_length"]] if op in ("intersect-wo", "overlaps-wo", "overlaps-wao") else []
            row = nothing(r, row)
        elif op == "strands-closest":
            row = nothing(r, [r[k] for k in [*BED[:6], *["b_" + k for k in BED[:6]]] if k in r])
        elif op == "closest-d":
            row = [r["chrom"], r["start"], r["end"], *([r["name"]] if "name" in r else []), r["b_chrom"], r["b_start"], r["b_end"], *([r["b_name"]] if "b_name" in r else []), r["distance"]]
        elif op == "genomecov-bg":
            row = [r["chrom"], r["start"], r["end"], r["depth"]]
        elif op in ("merge", "strands-merge"):  # BioLang adds the first interval's name, score and strand; the site says so
            row = [r["chrom"], r["start"], r["end"]]
        else:
            row = [r["chrom"], r["start"], r["end"], *[r.get(k) for k in ("name", "score", "strand")]]
        # Columns that bedtools leaves out may only be empty ones.
        out.append([str(x) for x in row[:width] + [x for x in row[width:] if x not in (None, ".")]])
    return out


def nothing(r, row):
    """bedtools' way to write that there is no interval of b: . -1 -1 and dots."""
    if r["b_chrom"] is not None:
        return row
    keys = [k for k in r if k in BED[:6]]
    own = row[:len(keys)]
    return own + [-1 if i in (1, 2, 4) else "." for i in range(len([k for k in r if k in ["b_" + x for x in BED[:6]]]))] + ([0] if "overlap_length" in r else [])


def is_110(bl, work):
    """Whether bl is 1.10 or later, by what it can do: builds before a release print the last one's number."""
    (work / "probe.bl").write_text('print(len(flank([{chrom: "c", start: 1, end: 2}], 1, "both", {c: 9})))\n', encoding="utf-8", newline="\n")
    return subprocess.run([bl, "run", "probe.bl"], cwd=work, env={**os.environ, "BIOLANG_NO_UPDATE_CHECK": "1"}, capture_output=True, timeout=60).returncode == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bl", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default=str(Path.home() / ".cache/biolang-conformance"))
    ap.add_argument("--more", action="store_true", help="try the options in SHORT with a version before 1.10 too, to compare")
    a = ap.parse_args()
    a.cache = Path(a.cache).resolve()
    a.cache.mkdir(parents=True, exist_ok=True)
    root = formats.fetch("bedtools2", a.cache) / "test"
    work = Path(tempfile.mkdtemp())
    more = a.more or is_110(a.bl, work)
    found = []
    for c in COMMANDS:
        for name, line, want in tests(root / c, c):
            job, why = translate(c, line, more)
            if job and want is None:
                job, why = None, "its expected output is made by another command"
            found.append([c, name, re.sub(r"\s*>\s*obs\s*$", "", line).replace("$BT", "bedtools"), job, want, why])
    shutil.copy(HERE / "intervals.bl", work)
    run = [t for t in found if t[3]]
    path = lambda c, f: "-" if f == "-" else (root / c / f).as_posix()
    (work / "jobs.txt").write_text("\n".join(f"{j[0]}\t{path(c, j[1])}\t{path(c, j[2])}\t{j[3]}\t{i}.json\t{path(c, j[4])}\t{j[5] if len(j) > 5 else '-'}" for i, (c, _, _, j, _, _) in enumerate(run)), encoding="utf-8", newline="\n")
    r = subprocess.run([a.bl, "run", "intervals.bl"], cwd=work, env={**os.environ, "BIOLANG_NO_UPDATE_CHECK": "1"}, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    if r.returncode:
        raise SystemExit(r.stdout + r.stderr)
    rows = []
    for i, (c, name, line, job, want, _) in enumerate(run):
        d = json.loads((work / f"{i}.json").read_text(encoding="utf-8"))
        want = [l.split("\t") for l in want.split("\n") if l.strip() and not l.startswith("#")]
        if "cannot open" in d.get("error", ""):
            raise SystemExit(d["error"])
        if "error" in d:
            result, note = "fail", d["error"].replace(root.as_posix() + "/", "")
        else:
            got = table(job[0], d["rows"], want)
            result, note = ("pass", NOTE if job[0].startswith(("overlaps-", "strands-")) else "") if sorted(got) == sorted(want) else ("fail", difference(got, want))
        rows.append([f"{c} {name}", line, result, note.replace("\n", " ")[:300]])
    rows += [[f"{c} {name}", line, "not run", why] for c, name, line, job, _, why in found if not job]
    with open(a.out + ".csv", "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(["test", "command", "result", "note"])
        w.writerows(rows)
    n = Counter((r[0].split()[0], r[2]) for r in rows)
    for k in sorted(n):
        print(*k, n[k])


def difference(got, want):
    a, b = Counter(map(tuple, got)), Counter(map(tuple, want))
    extra, lost = list((a - b).elements()), list((b - a).elements())
    show = lambda x: " ".join(x[0]) if x else "nothing"
    return f"{len(got)} rows, expected {len(want)}; gives {show(extra)}, expected {show(lost)}"


if __name__ == "__main__":
    main()
