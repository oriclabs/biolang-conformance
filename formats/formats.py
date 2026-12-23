"""Reads the official test files of each format with a released `bl` and
compares every value with the answer the test set gives.

  SAM, BAM, CRAM, VCF   samtools/hts-specs, the test files of the GA4GH formats
  FASTA, FASTQ          Biopython's test files; the FASTQ ones are those of
                        Cock and others (2010), which define the variants

  python formats/formats.py --bl path/to/bl --out formats-linux-x86_64

Needs Biopython, which gives the expected FASTA and FASTQ records. The files are
downloaded at a fixed commit. A SAM or VCF file states its own values; a CRAM
file has a SAM file beside it with its content. BAM and CRAM 3.1 files are
compared with what samtools 1.25 printed for them (expected.json).
"""
import argparse, csv, hashlib, io, json, os, re, shutil, stat, subprocess, sys, tarfile, tempfile, urllib.request, warnings
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = {
    "hts-specs": ("samtools/hts-specs", "510c107ba89aa13113818c9e4fa3071283cb7f7b", "test/"),
    "biopython": ("biopython/biopython", "7a9c76cce8c6a58db791be2b12a135af210cedf2", "Tests/"),
}
# Files with comment lines before the first record: Biopython reads them as
# formats of their own (fasta-blast, fasta-pearson).
OTHER_DIALECTS = {"aster_blast.pro", "aster_pearson.pro"}
INTS = {1, 3, 4, 7, 8}
SAM = ["QNAME", "FLAG", "RNAME", "POS", "MAPQ", "CIGAR", "RNEXT", "PNEXT", "TLEN", "SEQ", "QUAL"]
FIELDS = {"sam": SAM, "bam": SAM, "cram": SAM, "vcf": ["CHROM", "POS", "ID", "REF", "ALT", "QUAL", "FILTER", "INFO"],
          "fasta": ["id", "description", "sequence"], "fastq": ["id", "description", "sequence", "quality"]}
WHOLE = {"FLAG", "POS", "MAPQ", "PNEXT", "TLEN"}
MAY_BE_NULL = {"ID", "QUAL", "FILTER", "INFO", "description"}  # of VCF, FASTA and FASTQ
MARK = ".biolang-conformance"


def new_folder(path):
    """An empty folder, so that nothing of an earlier run can be read as a
    result of this one. Only deletes a folder that an earlier run made."""
    path = Path(path)
    if path.exists() and any(path.iterdir()):
        if not (path / MARK).exists():
            raise SystemExit(f"{path} has files that this program did not make. Name another folder.")

        def writable(do, name, _):  # Go saves its modules read-only
            os.chmod(name, stat.S_IWRITE | stat.S_IREAD | stat.S_IEXEC)
            do(name)
        shutil.rmtree(path, **{"onexc" if sys.version_info >= (3, 12) else "onerror": writable})
    path.mkdir(parents=True, exist_ok=True)
    (path / MARK).write_text("Made by biolang-conformance, which empties this folder at every run.\n")
    return path


def fetch(name, cache):
    repo, commit, part = SOURCES[name]
    to = cache / f"{name}-{commit[:12]}"
    if not to.exists():
        data = urllib.request.urlopen(f"https://github.com/{repo}/archive/{commit}.tar.gz", timeout=120).read()
        work = Path(tempfile.mkdtemp(dir=cache))
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            for m in tar:
                rel = m.name.split("/", 1)[-1]
                if m.isfile() and rel.startswith(part) and ".." not in rel:
                    f = work / rel
                    f.parent.mkdir(parents=True, exist_ok=True)
                    f.write_bytes(tar.extractfile(m).read())
        work.rename(to)
    return to


def text(path):
    return path.read_bytes().decode("utf-8", "surrogateescape").replace("\r\n", "\n")


def sam_row(f):
    row = [int(x) if i in INTS else x for i, x in enumerate(f[:11])]
    if row[6] == "=":
        row[6] = row[2]
    return row


def expected_sam(path):
    return [sam_row(l.split("\t")) for l in text(path).split("\n") if l and not re.match(r"@[A-Z][A-Z]\t|@CO", l)]


def number(x):
    if x in (".", None, "", "nil"):
        return "missing"
    try:
        return str(float(x))
    except ValueError:  # not a number: never what the file says
        return x


def expected_vcf(path):
    rows = []
    for l in text(path).split("\n"):
        if l and not l.startswith("#"):
            c, p, i, r, a, q, f, extra = l.split("\t")[:8]
            rows.append([c, int(p), i, r, a, number(q), f, info(extra)])
    return rows


def value(x):
    if x is True:
        return x
    if x in (None, "None", "."):
        return "missing"
    try:
        return str(float(x))
    except ValueError:
        return x


def info(x):
    """INFO as {key: [values]}: BioLang gives it parsed, the file as text."""
    if isinstance(x, dict):
        return {k: [value(v) for v in (x[k] if isinstance(x[k], list) else [x[k]] if x[k] is True else str(x[k]).split(","))] for k in x}
    if x in (None, "", "."):
        return {}
    return {k: [value(v) for v in v.split(",")] if eq else [True] for k, eq, v in (f.partition("=") for f in x.split(";") if f)}


def expected_biopython(path, kind):
    from Bio import SeqIO
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if kind == "fasta":
            return [[r.id, r.description[len(r.id):].strip(), str(r.seq)] for r in SeqIO.parse(path, "fasta")]
        from Bio.SeqIO.QualityIO import FastqGeneralIterator
        with open(path, encoding="ascii") as h:
            return [[t.split(None, 1)[0] if t.split() else "", (t.split(None, 1) + ["", ""])[1].strip(), s, q] for t, s, q in FastqGeneralIterator(h)]


def digest(rows):
    # Mates at the same position: SAM leaves it open which one gets the minus sign.
    rows = [[*r[:8], abs(r[8]), *r[9:]] if r[3] == r[7] and r[2] == r[6] else r for r in rows]
    return hashlib.sha256("\n".join("\t".join(map(str, r)) for r in rows).encode()).hexdigest()


def jobs(hts, bio):
    ref = hts / "test/cram/ce.fa"
    for kind, base, pattern in (("sam", "test/sam", "*/*.sam"), ("bam", "test/bam", "*/*.bam"), ("cram", "test/cram", "3.*/*/*.cram"), ("vcf", "test/vcf", "*/*/*.vcf")):
        for p in sorted((hts / base).glob(pattern), key=Path.as_posix):
            yield kind, p, "/failed/" not in p.as_posix(), p.relative_to(hts / "test").as_posix(), ref
    for p in sorted((bio / "Tests/Quality").glob("*.fastq"), key=Path.as_posix):
        yield "fastq", p, not p.name.startswith("error_"), p.name, None
    for p in sorted([*(bio / "Tests/Fasta").glob("*.nu"), *(bio / "Tests/Fasta").glob("*.pro"), *(bio / "Tests/Fasta").glob("*.fa*"), *(bio / "Tests/GFF").glob("*.fna")], key=Path.as_posix):
        if p.name not in OTHER_DIALECTS:
            yield "fasta", p, True, p.name, None


def saved(path):
    """Whether the program finished this file. One it was writing when it stopped is not JSON."""
    try:
        json.loads(path.read_text(encoding="utf-8", errors="surrogateescape"))
        return True
    except (FileNotFoundError, ValueError):
        return False


def read_all(command, todo, work, env={}):
    """One run of the program reads every file; after a crash it goes on with the next."""
    left = list(range(len(todo)))
    for i in left:
        (work / f"{i}.json").unlink(missing_ok=True)
    env = {**os.environ, "BIOLANG_NO_UPDATE_CHECK": "1", **env}
    while left:
        lines = [f"{todo[i][0]}\t{todo[i][1].as_posix()}\t{i}.json\t{todo[i][4].as_posix() if todo[i][4] else '-'}" for i in left]
        (work / "jobs.txt").write_text("\n".join(lines), encoding="utf-8", newline="\n")
        r = subprocess.run(command, cwd=work, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        missing = [i for i in left if not saved(work / f"{i}.json")]
        if not missing:
            if r.returncode:
                raise SystemExit(f"{command} read every file and then failed: {(r.stderr or r.stdout)[-1500:]}")
            return
        if len(missing) == len(todo):
            raise SystemExit(f"{command} read nothing: {(r.stderr or r.stdout)[-1500:]}")
        said = re.search(r"panicked at .*?\n(.*)", r.stderr or "")
        (work / f"{missing[0]}.json").write_text(json.dumps({"crash": said[1] if said else (r.stderr or r.stdout)[-300:]}), encoding="utf-8")
        left = missing[1:]


def undefined(name, got, want):
    """CRAM can leave out read names and qualities. The specification lets the
    reader choose what it gives instead; the test files show them as
    file.cram:number and as question marks."""
    if name == "QNAME":
        return re.match(r"1001_name\.cram:\d+$", str(want)) is not None
    return name == "QUAL" and isinstance(want, str) and "??????????" in want and len(got) == len(want) and all(w in ("?", g) for g, w in zip(got, want))


def incomplete(kind, rows):
    """What a row lacks, or None. Every row has each field of its format, and no other."""
    if not isinstance(rows, list):
        return "the result is not a list of records"
    for n, r in enumerate(rows, 1):
        if not isinstance(r, list) or len(r) != len(FIELDS[kind]):
            return f"record {n} has {len(r) if isinstance(r, list) else 'no'} fields, expected {len(FIELDS[kind])}"
        for i, name in enumerate(FIELDS[kind]):
            x = r[i]
            if name in WHOLE:
                if type(x) is not int:
                    return f"record {n}, {name}: {str(x)[:60]!r} is not a whole number"
            elif x is None and name in MAY_BE_NULL and kind in ("vcf", "fasta", "fastq"):
                pass
            elif type(x) not in ((str, dict) if name == "INFO" else (str, int, float) if name == "QUAL" and kind == "vcf" else (str,)):
                return f"record {n}, {name}: {str(x)[:60]!r} is not text"
    return None


def same(kind, got, want):
    """The first difference, or None."""
    if len(got) != len(want):
        return f"{len(got)} records, expected {len(want)}"
    for n, (g, w) in enumerate(zip(got, want, strict=True), 1):
        for name, a, b in zip(FIELDS[kind], g, w, strict=True):
            if a != b and not undefined(name, a, b):
                at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), 0) if isinstance(a, str) and isinstance(b, str) else 0
                if len(str(b)) > 60 and at:
                    return f"record {n}, {name}, from letter {at + 1}: {a[at:at + 20]!r}, expected {b[at:at + 20]!r}"
                return f"record {n}, {name}: {str(a)[:60]!r}, expected {str(b)[:60]!r}"
    return None


def shape(kind, rows):
    if kind in ("sam", "bam", "cram"):
        return [[*r[:6], r[2] if r[6] == "=" else r[6], *r[7:]] for r in rows]
    if kind == "vcf":
        return [[r[0], r[1], r[2] or ".", r[3], r[4], number(r[5]), r[6] or ".", info(r[7])] for r in rows]
    return [[x or "" for x in r] for r in rows]


def judge(d, kind, path, valid, name, recorded):
    """pass, fail, read, refused or crashed, and what differed."""
    if "cannot open" in d.get("error", ""):
        raise SystemExit(d["error"])
    if "crash" in d:
        result, note = "crashed", d["crash"]
    elif not valid:
        result, note = ("refused", d["error"]) if "error" in d else ("read", "")
    elif "error" in d:
        result, note = "fail", d["error"]
    elif incomplete(kind, d["rows"]):
        result, note = "fail", incomplete(kind, d["rows"])
    else:
        got = shape(kind, d["rows"])
        twin = path.with_suffix(".sam")
        if name in recorded:
            note = None if digest(got) == recorded[name]["sha256"] else f"{len(got)} records; samtools gives {recorded[name]['records']} with other values"
        elif kind in ("sam", "cram") and (kind == "sam" or twin.exists()):
            note = same(kind, got, expected_sam(twin))
        elif kind == "vcf":
            note = same(kind, got, expected_vcf(path))
        elif kind in ("fasta", "fastq"):
            note = same(kind, got, expected_biopython(path, kind))
        else:
            note = "no recorded answer"
        result = "fail" if note else "pass"
    return result, " ".join((note or "").replace(str(path), path.name).replace(path.as_posix(), path.name).split())[:300]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bl", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default=str(Path.home() / ".cache/biolang-conformance"))
    ap.add_argument("--keep", help="a new folder for what the program printed")
    a = ap.parse_args()
    if a.keep and Path(a.keep).exists() and any(Path(a.keep).iterdir()):
        raise SystemExit(f"{a.keep} is not empty. Name a new folder, so that earlier results stay as they are.")
    cache = Path(a.cache).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    hts, bio = fetch("hts-specs", cache), fetch("biopython", cache)
    todo = list(jobs(hts, bio))
    work = new_folder(a.keep or tempfile.mkdtemp())
    shutil.copy(HERE / "read.bl", work / "read.bl")
    read_all([a.bl, "run", "read.bl"], todo, work)
    recorded = json.loads((HERE / "expected.json").read_text()) if (HERE / "expected.json").exists() else {}
    rows = []
    for i, (kind, path, valid, name, _) in enumerate(todo):
        d = json.loads((work / f"{i}.json").read_text(encoding="utf-8", errors="surrogateescape"))
        result, note = judge(d, kind, path, valid, name, recorded)
        rows.append([kind.upper(), name, "valid" if valid else "invalid", result, note])
    with open(a.out + ".csv", "w", newline="", encoding="utf-8", errors="replace") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(["format", "file", "file_is", "result", "note"])
        w.writerows(rows)
    c = Counter((r[0], r[2], r[3]) for r in rows)
    for k in sorted(c):
        print(*k, c[k])
    return rows


if __name__ == "__main__":
    main()
