"""HG002, a known human genome, read with a released `bl`.

  python formats/genome.py --bl path/to/bl --out genome-linux-x86_64

Reads all 4 million variants of the Genome in a Bottle benchmark v4.2.1 and
compares the counts with those of bcftools, and arithmetic on its confident
regions with bedtools. genome-expected.tsv has their answers, made with
genome-reference.sh. Downloads 185 MB the first time. Needs only Python.
"""
import argparse, csv, hashlib, json, os, shutil, subprocess, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = "https://ftp-trace.ncbi.nlm.nih.gov/giab/ftp/release/"
FILES = {
    "HG002_GRCh38_1_22_v4.2.1_benchmark.vcf.gz": ("AshkenazimTrio/HG002_NA24385_son/NISTv4.2.1/GRCh38/", "adb4d4a50048aa13353a06b84fcfcbca09a5d17525efaa4cea44f8822e81175c"),
    "HG002_GRCh38_1_22_v4.2.1_benchmark.vcf.gz.tbi": ("AshkenazimTrio/HG002_NA24385_son/NISTv4.2.1/GRCh38/", "23162712553413b10f88916c28bd1238deb703a7237be2910440773beea71894"),
    "HG002_GRCh38_1_22_v4.2.1_benchmark_noinconsistent.bed": ("AshkenazimTrio/HG002_NA24385_son/NISTv4.2.1/GRCh38/", "fba9a57c36ec88e5d14ea3e259c8866c7935f4998d3ec0fa2d6c3962da5b5575"),
    "HG001_GRCh38_1_22_v4.2.1_benchmark.bed": ("NA12878_HG001/NISTv4.2.1/GRCh38/", "dc3485e60447a3e863c34dfc063c3710ea5ed5efae50855c5197ba62538263b9"),
}
COLUMNS = {"variants": ["chrom", "variants", "several_alts", "snps", "indels", "transitions", "transversions", "heterozygous"],
           "regions": ["region", "variants", "positions"], "intervals": ["name", "rows", "bases"]}


def get(folder, name):
    to, (where, sha) = folder / name, FILES[name]
    if not to.exists():
        with urllib.request.urlopen(SITE + where + name, timeout=300) as r, open(folder / (name + ".part"), "wb") as f:
            shutil.copyfileobj(r, f, 1 << 20)
        (folder / (name + ".part")).rename(to)
    h = hashlib.sha256()
    with open(to, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    if h.hexdigest() != sha:
        raise SystemExit(f"{name}: its SHA-256 is {h.hexdigest()}, expected {sha}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bl", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default=str(Path.home() / ".cache/biolang-conformance"))
    a = ap.parse_args()
    folder = Path(a.cache).resolve() / "giab"
    folder.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda n: get(folder, n), FILES))
    shutil.copy(HERE / "genome.bl", folder)
    r = subprocess.run([a.bl, "run", "genome.bl"], cwd=folder, env={**os.environ, "BIOLANG_NO_UPDATE_CHECK": "1"}, capture_output=True, text=True, encoding="utf-8", timeout=1200)
    if r.returncode:
        raise SystemExit(r.stderr)
    d = json.loads(r.stdout)
    d["intervals"] = [{"name": k, **v} for k, v in d["intervals"].items()]
    rows = []
    expected = (HERE / "genome-expected.tsv").read_text().splitlines()
    for part, cols in COLUMNS.items():
        got, want = sorted(x[cols[0]] for x in d[part]), sorted(l.split("\t")[1] for l in expected if l.split("\t")[0] == part)
        if got != want:
            raise SystemExit(f"{part}: rows for {got}, expected {want}")
    for line in expected:
        part, name, *want = line.split("\t")
        cols = COLUMNS[part]
        got = next(x for x in d[part] if x[cols[0]] == name)
        for c, w in zip(cols[1:], want, strict=True):
            rows.append([part, name, c, int(got[c]), int(w), "pass" if int(got[c]) == int(w) else "fail"])
    with open(a.out + ".csv", "w", newline="") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(["part", "name", "quantity", "biolang", "reference", "result"])
        w.writerows(rows)
    bad = [r for r in rows if r[5] == "fail"]
    print(f"{len(rows) - len(bad)} of {len(rows)} numbers agree")
    for b in bad:
        print(*b)


if __name__ == "__main__":
    main()
