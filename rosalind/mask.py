#!/usr/bin/env python3
"""Writes results/<version>/rosalind-masked.json from the private solutions.

    python rosalind/mask.py <private repository> <commit that ran> <version> <branch of the SDK programs>

Rosalind asks that solutions stay private, so the lines that solve the problem
are masked and the rest of the program is shown. Masked are
  - every line that calls a function which is not in PLAIN or the program's own
  - then the lines with the most logic, until a quarter of the working lines
Of a masked line the start (`let name =`) and an opening brace stay. Comments
that explain the method, and printed explanations, are left out.
"""
import csv, hashlib, io, json, re, subprocess, sys, zipfile
from pathlib import Path

BAR = "\u2588" * 12
PLAIN = set("""println print str len range push int float join split trim lines map filter each sort sort_by reverse sum min max abs
round floor enumerate zip keys values contains substr upper lower to_list slice concat append first last any all is_nil assert
if while for return and or not in fn""".split())
TEXT = re.compile(r'"(?:[^"\\\\]|\\\\.)*"')
OUTPUT = re.compile(r'\s*(println\(|assert )')
CALL = re.compile(r"([A-Za-z_]\w*)\s*\(")


def logic(line):
    """How much of the solution a line carries."""
    s = TEXT.sub('""', line)
    return 2 * len(CALL.findall(s)) + 2 * len(re.findall(r"[-+*/%<>]=?|==|!=|\band\b|\bor\b", s.replace("|>", ""))) + 2 * s.count("[") + len(s.strip()) / 30


def hide(line):
    """The line with its working part masked."""
    if re.match(r"\s*fn ", line):  # a function on one line: its body
        return line[:line.index("{") + 1] + " " + BAR + (" }" if line.rstrip().endswith("}") else "")
    start = re.match(r"\s*(?:(?:let )?[A-Za-z_]\w*(?:\[[^=]*\])? = |\|> |return |if |while |for |fn )?", line)[0]
    end = re.search(r"(\s*\{)?$", line)[0]
    return start + BAR + end


def mask(text):
    lines = text.replace("\r\n", "\n").rstrip("\n").split("\n")
    own = set(re.findall(r"\bfn (\w+)", text)) | set(re.findall(r"\blet (\w+) = \|", text))
    kept, header, telling, test = [], True, False, None
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("#"):
            telling = header and (telling or bool(re.match(r"# (Given|Return):", s)))
            if header and (i == 0 or s.startswith("# https:") or telling):
                kept.append(s)
            telling = telling and not s.endswith(".")
            continue
        header = header and not s
        line = re.sub(r'\s+#[^"]*$', "", line)
        # Of a test, only what the result is compared with.
        if re.match(r"fn test_", line):
            test = [line]
            continue
        if test is not None:
            if re.match(r"assert .*==", s) and s.count("(") == s.count(")") and not s.endswith(",") and not CALL.findall(TEXT.sub("", s).replace("str(", "").replace("round(", "").replace("len(", "")[7:]) and all("got" in m or "==" in s.split(m)[-1] or s.endswith(m) and s.count(m) == 1 and ", " + m not in s for m in TEXT.findall(s)[-1:]):
                test.append(line.rstrip())
            elif line == "}":
                kept += [*test, "}"] if len(test) > 1 else []
                test = None
            continue
        # A program that explains its answer does so in text printed without a label.
        if s.startswith("println(") and not re.match(r'println\("(\\n)?(Result|Expected|Sample)[^"]*"', s) and not CALL.findall(TEXT.sub("", s[7:])):
            continue
        if re.match(r'println\("(\\n)?Expected', s) and ("\u2014" in s or len(re.findall(r"\b[a-z]{2,}\b", s)) > 5):
            continue
        kept.append(line.rstrip())
    data = re.compile(r"(let \w+ = )?[\[\]{}\s,.\-\d():]*$")
    work = [i for i, line in enumerate(kept) if line.strip() and not line.startswith("#") and not data.match(TEXT.sub("", re.sub(r'\b(dna|rna|protein)(?=")|\b\w+:(?=\s|$)', "", line)))
            and not re.match(r"\s*(fn test_|\}|\]|\)|else)", line)]
    calls = lambda line: set(CALL.findall(TEXT.sub('""', line)))
    constants = {i for i, line in enumerate(kept) if re.match(r"let (dominant_probability|stop_codons|tables) = ", line)}
    hidden = constants | {i for i, line in enumerate(kept) if not line.startswith("#") and calls(line) - PLAIN - own}
    solving = [i for i in work if not OUTPUT.match(kept[i]) and not kept[i].strip().startswith("fn ")]
    for i in sorted(solving, key=lambda i: -logic(kept[i])):
        done = len(hidden & set(solving) - constants)
        if done and done * 4 >= len(solving):
            break
        hidden.add(i)
    out = "\n".join(hide(line) if i in hidden else line for i, line in enumerate(kept))
    return re.sub(r"\n{3,}", "\n\n", out).strip(), len(hidden), len(solving)


# The SDK programs, with the results check.py wrote on the same branch.
SDKS = {"python": "py", "r": "R", "javascript": "mjs", "dotnet": "cs", "go": "go", "dart": "dart"}
# Reading, writing and the value types: calls into BioLang that solve nothing.
READING = {"readfasta", "readfastq", "readtext", "writetext", "ncbisequence", "uniprotfasta", "dna", "rna", "protein", "close"}


def mask_sdk(text, lang):
    note = "#" if lang in ("python", "r") else "//"
    lines = text.replace("\r\n", "\n").rstrip("\n").split("\n")
    top = []
    while lines and lines[0].startswith(note):
        top.append(lines.pop(0)[len(note):].strip())
    first = re.match(r".*?[.](?= |$)", " ".join(top[: top.index("") if "" in top else None]))[0]
    lines = [re.sub(rf"\s*(?<![:\"']){note}(?= ).*$", "", x).rstrip() for x in lines if not x.strip().startswith(note)]
    into = r"\bs\.([A-Z]\w*)" if lang == "go" else r"\bbl[.$]([A-Za-z]\w*)"
    does = lambda s: {x.lower().replace("_", "") for x in re.findall(into, s)} - READING
    head = re.compile(r"\s*(import |package |using |namespace |library|\[Problem|public static|func |def |Object |export |const biolang|solve <-|[{}\])]*[,;]?\s*$|\"|if err|return nil, err|return err)")
    given = lambda x: lang == "javascript" and re.fullmatch(r"(const|let) [\w\s,=:{}\[\].;-]*", re.sub(r"'[^']*'", "", x).strip())  # an input
    work = [i for i, x in enumerate(lines) if x.strip() and not head.match(x) and not given(x)]
    hidden = {i for i, x in enumerate(lines) if does(x)}
    for i in sorted(work, key=lambda i: -logic(lines[i])):
        if hidden and len(hidden) * 4 >= len(work):
            break
        hidden.add(i)

    def cover(line):
        start = re.match(r"\s*(?:(?:(?:const|final|let|var|int|string|double) )?[A-Za-z_][\w, .\[\]]*? ?(?::=|<-|=(?![=>])) ?|return |if |for |foreach |while |\.)?", line)[0]
        end = re.search(r"(\s*[{:]|;|,)?$", line)[0]
        return start + BAR + end

    out = "\n".join(cover(x) if i in hidden else x for i, x in enumerate(lines))
    return f"{note} {first}\n" + re.sub(r"\n{3,}", "\n\n", out).strip("\n"), len(hidden)


def add_sdks(found, private, branch):
    folders = {"armory": "Armory", "heights": "Algorithmic Heights", "stronghold": "Bioinformatics Stronghold", "textbook": "Textbook Track"}
    files = zipfile.ZipFile(io.BytesIO(subprocess.run(["git", "-C", private, "archive", "--format=zip", branch, "sdk"], capture_output=True, check=True).stdout))
    for lang, ext in SDKS.items():
        results = json.loads(files.read(next(n for n in files.namelist() if re.fullmatch(rf"sdk/results-[\d.]+/{lang}\.json", n))))[lang]
        for name, passed in results.items():
            track, problem = name.split("/")
            path = f"sdk/{lang}/{'lib/' if lang == 'dart' else ''}{name}.{ext}"
            entry = found[f"{folders[track]}/{problem.upper()}"].setdefault("sdks", {})[lang] = {"result": "Pass" if passed else "Fail"}
            if passed:
                data = files.read(path)
                if lang == "javascript":  # plain JavaScript where BioLang has no function for it
                    entry["biolang"] = bool(re.search(r"\bbl\.\w", data.decode("utf-8")))
                code, masked = mask_sdk(data.decode("utf-8"), lang)
                entry.update(sha256=hashlib.sha256(data).hexdigest(), masked=masked, code=code)


def main(private, commit, version, branch):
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
            text, masked, of = mask(data.decode("utf-8"))
            if not masked:
                raise SystemExit(f"{f}: nothing was masked")
            found[f"{track}/{f.stem.upper()}"] = {"sha256": hashlib.sha256(data).hexdigest(), "masked": masked, "of": of, "code": text}
    add_sdks(found, private, branch)
    missing = ran - {tuple(k.split("/")) for k in found}
    print(len(found), "programs; no program for", [m[1] for m in missing] or "none")
    (folder / "rosalind-masked.json").write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


main(*sys.argv[1:])
