"""Writes the suites of the site, results/<version>/suites/*.json, from the
CSV files of formats.py, sdks.py, intervals.py and genome.py.

  python formats/suites.py 1.9.2 "23 December 2026"
"""
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SYSTEMS = {"linux-x86_64": "Linux", "windows-x86_64": "Windows"}
REPO = "https://github.com/oriclabs/biolang-conformance"
HTS = "https://github.com/samtools/hts-specs/tree/510c107ba89aa13113818c9e4fa3071283cb7f7b/test"


def main(version, date):
    folder = ROOT / "results" / version

    def load(kind):
        runs = {name: list(csv.DictReader(open(folder / f"{kind}-{s}.csv", encoding="utf-8"))) for s, name in SYSTEMS.items()}
        a, b = runs.values()
        for x, y in zip(a, b, strict=True):
            if list(x.values()) != list(y.values()):
                raise SystemExit(f"{kind}: Linux and Windows differ\n{x}\n{y}")
        return a

    def links(kind):
        return [[f"{kind}-{s}.csv", f"{name} CSV"] for s, name in SYSTEMS.items()]

    def save(name, **suite):
        (folder / "suites" / f"{name}.json").write_text(json.dumps({"id": name, **suite}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(name, suite["agree"])

    how = f"The released program, on Linux and Windows, {date}. Both gave the same results."
    files = load("formats")

    def file_suite(name, kinds, failures, **suite):
        mine = [r for r in files if r["format"] in kinds]
        valid = [r for r in mine if r["file_is"] == "valid"]
        invalid = [r for r in mine if r["file_is"] == "invalid"]
        good = sum(r["result"] == "pass" for r in valid)
        word = {"pass": "Pass", "refused": "Refused", "read": "Read without an error"}
        rows = [[r["file"], r["format"], r["file_is"].capitalize(), word.get(r["result"]) or ("Fail, crashed: " if r["result"] == "crashed" else "Fail: ") + r["note"]] for r in mine]
        suite["about"] = suite["about"].replace("{invalid}", str(len(invalid))).replace("{refused}", str(sum(r["result"] == "refused" for r in invalid)))
        refused = sum(r["result"] == "refused" for r in invalid)
        save(name, area="File formats", agree=f"{good} of {len(valid)} valid files", rest=f"{refused} of {len(invalid)} invalid files refused", how=how, failures=failures(valid), columns=["File", "Format", "The file is", "Result"], rows=rows, **suite)

    def expect(rows, groups):
        """Every failing file belongs to one explanation, with the number it covers."""
        left = [r for r in rows if r["result"] != "pass"]
        out = []
        for test, sentence in groups:
            hit = [r for r in left if test(r)]
            left = [r for r in left if not test(r)]
            if hit:
                out.append(sentence.replace("{n}", str(len(hit))))
        if left:
            raise SystemExit(f"no explanation for {left}")
        return out

    NAMES = {"python": "Python", "r": "R", "javascript": "JavaScript", "browser": "Browser", "dotnet": ".NET", "go": "Go", "dart": "Dart", "c": "C"}
    runs = [list(csv.DictReader(open(folder / f"formats-sdks-{s}.csv", encoding="utf-8"))) for s in SYSTEMS]
    for x, y in zip(*runs, strict=True):
        if [x[k] for k in ("file", *NAMES)] != [y[k] for k in ("file", *NAMES)]:
            raise SystemExit(f"formats-sdks: Linux and Windows differ\n{x}\n{y}")
    valid = [(r, f) for r, f in zip(runs[0], files, strict=True) if r["file_is"] == "valid"]
    assert all(r["file"] == f["file"] for r, f in valid)
    rows = [[r["file"], r["format"], *("Pass" if r[k] == "pass" else "Fail" for k in NAMES)] for r, _ in valid]
    # Where a package does not do what the program bl does with a valid file.
    other = [(k, r["format"], f["result"]) for r, f in valid for k in NAMES if (r[k] == "pass") != (f["result"] == "pass")]
    if {(k, kind) for k, kind, _ in other} != {("javascript", "CRAM"), ("browser", "CRAM")}:
        raise SystemExit(f"no explanation for {set(other)}")
    crams = sum(r["format"] == "CRAM" for r, _ in valid)
    same = len(valid) - sum(f["result"] == "pass" for _, f in valid)
    save("formats-sdks", area="File formats", title="The same files through every SDK and the browser", **{"with": "The files' own text, samtools and Biopython"},
         agree=f"{sum(r[k] == 'pass' for r, _ in valid for k in NAMES)} of {len(valid) * len(NAMES)} readings",
         about=f"The {len(valid)} valid files of the SAM, BAM, CRAM, VCF, FASTA and FASTQ tests, read by one short program for each package and compared in the same way. The browser is a page in Chromium, which runs the JavaScript program's code. Python, R, .NET, Go, Dart and C agree on the files that <code>bl</code> agrees on, and no other. The files in the CSV that are not valid are there to see which are refused.",
         how=f"The published packages of {version}, on Linux and Windows, {date}. Both gave the same results.",
         links=[*links("formats-sdks"), [f"{REPO}/tree/main/formats/sdks", "Programs"], [f"{REPO}/blob/main/formats/sdks.py", "<code>sdks.py</code>"]],
         failures=[f"JavaScript, in Node and in the browser: the npm package of {version} has no CRAM reader, so all {crams} CRAM files fail.",
                   f"Every other failure is one of BioLang itself, in all the languages: {same} files, explained at <a href=\"/{version}/alignment-files/\">SAM, BAM and CRAM files</a> and <a href=\"/{version}/sequence-files/\">FASTA and FASTQ files</a>."],
         columns=["File", "Format", *NAMES.values()], rows=rows)

    code = lambda f: [f"{REPO}/blob/main/formats/{f}", f"<code>{f}</code>"]
    file_suite("alignment-files", {"SAM", "BAM", "CRAM"}, lambda v: expect(v, [
        (lambda r: r["result"] == "crashed", "{n} CRAM files crash the program: files whose reads are unmapped or lie on several chromosomes in one block, one with a header but no reads, and one whose read runs past the end of the reference."),
        (lambda r: r["file"].endswith("1003_qual.cram"), "In {n} CRAM file, three reads with a mate position but no mate chromosome are given the chromosome of the read."),
    ]) + ["Outside these files: a CRAM read without quality letters gets a row of <code>!</code>, the lowest quality, where samtools gives <code>*</code>. Two of <a href=\"https://github.com/samtools/htslib/tree/36f20e7c1f0bd4d094c4e91836f757caef16475a/test\">htslib's test files</a> show it: <code>auxf#values_java.cram</code> and <code>ce#5b_java.cram</code>."], title="SAM, BAM and CRAM files", **{"with": "The files' own SAM text, and samtools"},
        about="The test files that come with the <a href=\"https://github.com/samtools/hts-specs\">specifications of these formats</a>. The eleven columns of every read are compared, not the header or the optional tags, which BioLang's tables leave out. The set also has {invalid} files that break a rule. BioLang refuses {refused} of them and reads the others without a warning, so it is not a tool to validate files with. For comparison, samtools 1.25 refuses 49.",
        links=links("formats") + [[HTS, "Test files"], code("formats.py"), code("read.bl")])
    file_suite("variant-files", {"VCF"}, lambda v: expect(v, []), title="VCF files", **{"with": "The files' own text"},
        about="The VCF 4.1, 4.2, 4.3 and 4.5 test files that come with the <a href=\"https://github.com/samtools/hts-specs\">specification</a>. The eight fixed columns of every variant are compared, with INFO taken apart into its fields. The set also has {invalid} files that break a rule. BioLang refuses {refused} of them and reads the others without a warning, so it is not a tool to validate files with. For comparison, bcftools 1.23.1 refuses 62.",
        links=links("formats") + [[HTS + "/vcf", "Test files"], code("formats.py"), code("read.bl")])
    file_suite("sequence-files", {"FASTA", "FASTQ"}, lambda v: expect(v, [
        (lambda r: "not valid FASTQ" in r["note"] or "quality scores" in r["note"], "{n} FASTQ files have sequences wrapped over several lines. BioLang refuses them. The original format allows this, though sequencers no longer write it."),
        (lambda r: "sequence" in r["note"], "{n} files have lower-case letters, which often mark repeats. BioLang reads the right bases and turns them into capitals, so the marking is lost."),
    ]), title="FASTA and FASTQ files", **{"with": "Biopython"},
        about="Biopython's test files. The FASTQ ones are from the <a href=\"https://doi.org/10.1093/nar/gkp1137\">paper that defines the format's variants</a>. Names, sequences and quality letters are compared. The set also has {invalid} broken FASTQ files. BioLang refuses {refused}. The others have names that differ between the two header lines, or characters that are not allowed as a quality or a base.",
        links=links("formats") + [["https://github.com/biopython/biopython/tree/7a9c76cce8c6a58db791be2b12a135af210cedf2/Tests/Quality", "Test files"], code("formats.py"), code("read.bl")])

    tests = load("intervals")
    ran = [r for r in tests if r["result"] != "not run"]
    failures = expect(ran, [
        (lambda r: r["test"].startswith("closest"), "{n} tests of <code>closest</code>: bedtools counts one base more. Two intervals that touch are 1 apart in bedtools and 0 in BioLang."),
        (lambda r: r["test"].startswith("flank"), "{n} tests of <code>flank</code>: BioLang doesn't know where a chromosome ends, so flanks run past it."),
        (lambda r: "issue-919" in r["command"], "{n} test of <code>intersect</code>: BioLang keeps the first six columns of a BED file and drops the rest."),
        (lambda r: "expFormat" in r["command"], "{n} BED file writes a position as <code>8e02</code>. BioLang refuses it."),
        (lambda r: "a.gff" in r["command"], "{n} GFF file starts with display lines of the UCSC browser. BioLang refuses it."),
    ])
    save("intervals", area="File formats", title="BED and GFF intervals", **{"with": "bedtools"}, agree=f"{sum(r['result'] == 'pass' for r in ran)} of {len(ran)} tests", rest=f"{len(tests) - len(ran)} more tests not run",
         about=f"bedtools' own tests of <code>intersect</code>, <code>subtract</code>, <code>merge</code>, <code>closest</code>, <code>flank</code> and <code>genomecov</code>: a command and the output it must give. BioLang can do {len(ran)} of the {len(tests)}. The others use an option BioLang has no function for, read BAM or a pipe, or test an error message. For <code>merge</code> only the positions are compared: BioLang also gives the name, score and strand of the first interval, which bedtools leaves out. The <a href=\"/{version}/genome/\">human genome</a> page has the same operations on a million real intervals.",
         how=how, failures=failures, links=links("intervals") + [["https://github.com/arq5x/bedtools2/tree/v2.31.1/test", "bedtools' tests"], code("intervals.py"), code("intervals.bl")],
         columns=["Test", "Command", "Result"], rows=[[r["test"], r["command"], {"pass": "Pass", "fail": "Fail: " + r["note"]}.get(r["result"], "Not run: " + r["note"])] for r in tests])

    genome = load("genome")
    bad = [r for r in genome if r["result"] == "fail"]
    if any(r["quantity"] != "indels" for r in bad):
        raise SystemExit("an unexplained difference in genome")
    more = sum(int(r["biolang"]) - int(r["reference"]) for r in bad)
    total = sum(int(r["reference"]) for r in genome if r["quantity"] == "indels")
    calls = sum(int(r["biolang"]) for r in genome if r["quantity"] == "variants" and r["part"] == "variants")
    label = {"variants": "Variants", "several_alts": "Sites with several alternatives", "snps": "SNPs", "indels": "Indels", "transitions": "Transitions", "transversions": "Transversions", "heterozygous": "Heterozygous", "positions": "Sum of the positions", "rows": "Intervals", "bases": "Bases"}
    place = {"hg002": "Confident regions of HG002", "hg001": "Confident regions of HG001", "intersect": "Shared by both", "subtract": "HG002 without HG001", "merge_1000": "HG002, gaps up to 1,000 bases closed"}
    num = lambda x: f"{int(x):,}"
    save("genome", area="Variants", title="Variants of a known human genome", **{"with": "bcftools and bedtools"}, agree=f"{len(genome) - len(bad)} of {len(genome)} numbers",
         about=f"HG002 is a person whose genome the <a href=\"https://www.nist.gov/programs-projects/genome-bottle\">Genome in a Bottle</a> consortium has worked out as a reference. BioLang reads all {calls:,} variants of the benchmark, version 4.2.1, and counts them by chromosome, reads eight regions through the index, and compares the confident regions of HG002 with those of HG001. This tests reading and counting. BioLang doesn't find variants in sequencing reads, so there is no score for that.",
         how=how, failures=[f"Indels of {len(bad)} chromosomes: BioLang counts {more} more in {total:,}. They are replacements such as AC by T, which change the length but keep no base. bcftools files them under other."],
         links=links("genome") + [["https://ftp-trace.ncbi.nlm.nih.gov/giab/ftp/release/AshkenazimTrio/HG002_NA24385_son/NISTv4.2.1/GRCh38/", "Benchmark files"], code("genome.py"), code("genome.bl"), code("genome-reference.sh")],
         columns=["Where", "What", "BioLang", "Reference", "Result"],
         rows=[[place.get(r["name"], r["name"]), label[r["quantity"]], num(r["biolang"]), num(r["reference"]), r["result"].capitalize()] for r in genome])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
