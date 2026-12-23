"""Tests of the tests: results that are damaged on purpose must not pass.

  python -X utf8 -m unittest discover -s formats -p "test_*.py"

Needs Python 3.10 and Biopython, and no BioLang.
"""
import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "nist")]
import formats, intervals, nist

SDKS = [HERE / "sdks.py", HERE.parent / "nist/sdks.py"]

SAM = "@HD\tVN:1.6\nr1\t99\tchr1\t7\t30\t4M\t=\t37\t39\tACGT\tIIII\tNM:i:1\nr2\t16\tchr2\t9\t60\t3M\t*\t0\t0\tGGA\t#5I\n"
VCF = "##fileformat=VCFv4.3\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\nchr1\t5\trs1\tA\tC\t50.5\tPASS\tDP=3;AF=0.5,0.2;DB\nchr2\t8\trs2\tAT\tG\t20.5\tq10\tDP=9\n"
FASTA = ">s1 first one\nACGT\nAC\n>s2 other\nGGGA\n"
FASTQ = "@read1 lane 1\nATCG\n+\nIIII\n@read2 lane 2\nGGC\n+\n#5I\n"


def damaged(rows):
    """Every way to spoil one thing in the rows, with its name."""
    for n, row in enumerate(rows):
        for i, x in enumerate(row):
            def with_(value):
                new = copy.deepcopy(rows)
                new[n][i] = value
                return new
            yield f"record {n} without field {i}", [r if m != n else r[:i] + r[i + 1:] for m, r in enumerate(rows)]
            yield f"record {n}, field {i} null", with_(None)
            yield f"record {n}, field {i} empty", with_("")
            if isinstance(x, str):
                yield f"record {n}, field {i} longer", with_(x + "A")
                yield f"record {n}, field {i} shorter", with_(x[:-1])
                if x.lower() != x:
                    yield f"record {n}, field {i} lower case", with_(x.lower())
            elif isinstance(x, dict):
                for k in x:
                    yield f"record {n}, INFO without {k}", with_({a: b for a, b in x.items() if a != k})
                    yield f"record {n}, INFO {k} changed", with_({**x, k: "77"})
                yield f"record {n}, INFO with more", with_({**x, "ZZ": "1"})
            else:
                for other in (x + 1, -x - 1, x + 0.5, str(x), True):
                    yield f"record {n}, field {i} {other!r}", with_(other)
        yield f"record {n} with a field more", [r if m != n else r + ["x"] for m, r in enumerate(rows)]
        yield f"record {n} missing", rows[:n] + rows[n + 1:]
        yield f"record {n} twice", rows[:n + 1] + rows[n:]
    yield "other order", rows[::-1]
    yield "nothing", []
    yield "not a list", None


class Files(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def check(self, kind, name, content, rows, recorded={}):
        path = self.folder / name
        if content:
            path.write_text(content, encoding="utf-8", newline="\n")
        judge = lambda r: formats.judge({"rows": r}, kind, path, True, name, recorded)[0]
        self.assertEqual(judge(copy.deepcopy(rows)), "pass", "the right answer")
        n = 0
        for what, bad in damaged(rows):
            n += 1
            with self.subTest(kind=kind, damage=what):
                self.assertEqual(judge(bad), "fail")
        self.assertGreater(n, 25)

    SAM_ROWS = [["r1", 99, "chr1", 7, 30, "4M", "=", 37, 39, "ACGT", "IIII"], ["r2", 16, "chr2", 9, 60, "3M", "*", 0, 0, "GGA", "#5I"]]

    def test_sam(self):
        self.check("sam", "a.sam", SAM, self.SAM_ROWS)

    def test_cram(self):
        (self.folder / "a.sam").write_text(SAM, encoding="utf-8", newline="\n")
        self.check("cram", "a.cram", None, self.SAM_ROWS)

    def test_recorded(self):
        want = formats.digest(formats.shape("bam", copy.deepcopy(self.SAM_ROWS)))
        self.check("bam", "a.bam", None, self.SAM_ROWS, {"a.bam": {"sha256": want, "records": 2}})

    def test_vcf(self):
        self.check("vcf", "a.vcf", VCF, [["chr1", 5, "rs1", "A", "C", "50.5", "PASS", {"DP": 3, "AF": [0.5, 0.2], "DB": True}],
                                         ["chr2", 8, "rs2", "AT", "G", "20.5", "q10", {"DP": 9}]])

    def test_fasta(self):
        self.check("fasta", "a.fa", FASTA, [["s1", "first one", "ACGTAC"], ["s2", "other", "GGGA"]])

    def test_fastq(self):
        self.check("fastq", "a.fastq", FASTQ, [["read1", "lane 1", "ATCG", "IIII"], ["read2", "lane 2", "GGC", "#5I"]])

    def test_errors_and_crashes_never_pass(self):
        for d in ({"error": "no"}, {"crash": "no"}):
            self.assertIn(formats.judge(d, "sam", Path("a.sam"), True, "a.sam", {})[0], ("fail", "crashed"))
        for broken in ({}, {"row": []}):
            with self.assertRaises(KeyError):
                formats.judge(broken, "sam", Path("a.sam"), True, "a.sam", {})


class Runs(unittest.TestCase):
    TODO = [("fastq", Path(f"{i}.fastq"), True, str(i), None) for i in range(3)]

    def setUp(self):
        self.work = Path(tempfile.mkdtemp())

    def run_(self, code):
        (self.work / "p.py").write_text("from pathlib import Path\njobs = [l.split('\\t')[2] for l in open('jobs.txt')]\n" + code, encoding="utf-8")
        formats.read_all([sys.executable, "p.py"], self.TODO, self.work)
        return [json.loads((self.work / f"{i}.json").read_text()) for i in range(3)]

    def test_old_results_are_not_used(self):
        for i in range(3):
            (self.work / f"{i}.json").write_text('{"rows": "old"}')
        with self.assertRaises(SystemExit):
            self.run_("raise SystemExit(3)")
        self.assertEqual(list(self.work.glob("*.json")), [])

    def test_a_crash_is_the_file_it_happened_on(self):
        got = self.run_("for j in jobs:\n    if j == '1.json': raise SystemExit('stop')\n    Path(j).write_text('{\"rows\": []}')")
        self.assertEqual(["crash" in d for d in got], [False, True, False])

    def test_failing_after_the_last_file(self):
        with self.assertRaises(SystemExit):
            self.run_("for j in jobs: Path(j).write_text('{\"rows\": []}')\nraise SystemExit(1)")

    def test_folders(self):
        mine = formats.new_folder(self.work / "mine")
        (mine / "old.json").write_text("{}")
        self.assertFalse((formats.new_folder(mine) / "old.json").exists())
        other = self.work / "python"
        other.mkdir()
        (other / "thesis.txt").write_text("keep")
        with self.assertRaises(SystemExit):
            formats.new_folder(other)
        self.assertEqual((other / "thesis.txt").read_text(), "keep")


    def test_only_known_languages(self):
        for script in SDKS:
            for name in ("..", "", "python,../other"):
                with self.subTest(script=script, name=name):
                    done = subprocess.run([sys.executable, script, "--version", "0", "--only", name, "--work", str(self.work)], capture_output=True, text=True)
                    self.assertEqual(done.returncode, 2, done.stderr)

    def test_kept_results_stay(self):
        (self.work / "0.json").write_text("{}")
        done = subprocess.run([sys.executable, HERE / "formats.py", "--bl", "none", "--out", "none", "--cache", str(self.work / "c"), "--keep", str(self.work)], capture_output=True, text=True)
        self.assertIn("is not empty", done.stderr)
        self.assertTrue((self.work / "0.json").exists())


class Intervals(unittest.TestCase):
    def test_damage(self):
        rows = [{"chrom": "chr1", "start": 10, "end": 20, "name": "a", "score": "1", "strand": "+"},
                {"chrom": "chr1", "start": 30, "end": 40, "name": "b", "score": "2", "strand": "-"}]
        for width in (3, 6):
            source = [{k: r[k] if i < width else None for i, k in enumerate(r)} for r in rows]
            want = [[str(x) for x in list(r.values())[:width]] for r in source]
            judge = lambda r: sorted(intervals.table("subtract", r, want)) == sorted(want)
            self.assertTrue(judge(source))
            for n, r in enumerate(source):
                for k in list(r):
                    for value in ("other", None):
                        if r[k] != value:
                            with self.subTest(width=width, record=n, field=k, value=value):
                                self.assertFalse(judge([{**x, k: value} if m == n else x for m, x in enumerate(source)]))
                self.assertFalse(judge(source[:n] + source[n + 1:]))
                self.assertFalse(judge(source + [r]))
            self.assertFalse(judge([]))


class Numbers(unittest.TestCase):
    def test_score(self):
        self.assertEqual(nist.score("q", [1.0, 2.0], [1.0, 2.0], 9)["status"], "pass")
        for bad in (None, "1.0", True, float("nan"), float("inf"), 1.001, -1.0, 0, []):
            for got in ([bad, 2.0], [2.0, bad]):
                with self.subTest(got=got):
                    self.assertEqual(nist.score("q", got, sorted([1.0, 2.0], reverse=got[0] == 2.0), 9)["status"], "fail")
        for wrong in ([1.0], [1.0, 2.0, 3.0], []):
            with self.assertRaises(SystemExit):
                nist.score("q", wrong, [1.0, 2.0], 9)

    def test_missing_answers(self):
        class Gives:
            data = None

            def __init__(self, text, got):
                self.lines, self.got = text, got

            def text(self, *_):
                return self.lines, "sha"

            def run(self, _):
                return self.got, None
        lines = [""] * 40 + ["ybar: 2", "s: 1", "r(1): 0"] + [""] * 17 + ["1", "2", "3"]
        whole = nist.univariate(Gives(lines, [2.0, 1.0, 0.0]), "PiDigits")[2]
        self.assertEqual([c["status"] for c in whole], ["pass"] * 3)
        for got in ([2.0], [2.0, 1.0], [2.0, 1.0, None], []):
            with self.subTest(got=got):
                self.assertIn("fail", [c["status"] for c in nist.univariate(Gives(lines, got), "PiDigits")[2]])


if __name__ == "__main__":
    unittest.main()
