"""Writes the Seurat suite of a release from functions.tsv and results.tsv.

    python seurat/suite.py 1.10.0 "how it was run"

functions.tsv lists every function Seurat 6.0.1 exports. results.tsv says what
was compared and what came out; both come from the singlecell package of
BioLang. The pictures in results/<version>/seurat/ show Seurat's drawing on
the left and BioLang's on the right.
"""
import csv
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Compared by numbers, and not the same within the pass mark.
DIFFERS = {
    "TrajDETest": "the p-values of genes whose counts lie almost all in one cell differ by up to 0.16.",
    "RunMoransI": "Moran's I is the same, but its p-value comes from the formula. Seurat gets it by shuffling, so its smallest is 0.001.",
}
LESSONS = "Compared table by table in the lessons"
R_ONLY, MISSING = "Only needed in R", "Not in BioLang yet"


def rows_of(name):
    with open(ROOT / "seurat" / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main(version, how):
    found = {}
    for r in rows_of("results.tsv"):
        found.setdefault(r["seurat"], []).append(r)
    rows, counts = [], {}
    functions = rows_of("functions.tsv")
    for f in functions:
        if f["group"] == R_ONLY:
            continue
        mine = found.get(f["seurat"], [])
        numbers = [r for r in mine if r["kind"] == "measured" and not r["result"].startswith(LESSONS)]
        if f["group"] == MISSING:
            result = "Not in BioLang yet"
        elif f["seurat"] in DIFFERS:
            result = "Differs"
        elif numbers:
            result = "Pass"
        elif any(r["kind"] == "measured" for r in mine):
            result = "In lessons"
        elif any(r["kind"] == "drawn" for r in mine):
            result = "Picture"
        elif mine:
            result = "Own test"
        else:
            result = "Not measured"
        counts[result] = counts.get(result, 0) + 1
        rows.append([f["seurat"], f["group"], result, "; ".join(r["result"] for r in mine), "; ".join(dict.fromkeys(r["data"] for r in mine if r["data"]))])
    compared = counts["Pass"] + counts.get("Differs", 0)
    r_only = sum(f["group"] == R_ONLY for f in functions)
    with open(ROOT / "seurat" / "pictures.tsv", encoding="utf-8", newline="") as f:
        pictures = list(csv.DictReader(f, delimiter="\t"))
    suite = {
        "id": "seurat",
        "area": "Single cells",
        "title": "Seurat's functions",
        "with": "Seurat 6.0.1",
        "agree": f"{counts['Pass']} of {compared} functions compared by numbers",
        "rest": f"{counts['Picture']} more compared as pictures, {counts['Not measured']} not measured",
        "about": f"<a href=\"https://satijalab.org/seurat/\">Seurat</a> is the R package most used for single-cell data. It exports {len(functions)} functions. {r_only} are only needed in R and are left out here. "
                 "Pass means the same cells, genes, groups and order, and numbers within 0.00001. "
                 "Picture: both drew the plot and the pixels were compared, without a pass mark. In lessons: the tables were compared in lessons of the Harvard single-cell course. "
                 "Own test: BioLang tests the function, but nobody compared it with Seurat. The data column says how much was compared; where it says made-up, no real data were used. "
                 "The people behind Seurat have no part in this.",
        "how": how,
        "failures": [f"{k}: {v}" for k, v in DIFFERS.items()],
        "links": [["https://github.com/oriclabs/biolang-conformance/tree/main/seurat", "Lists and script"]],
        "columns": ["Function", "Group", "Result", "What came out", "Data"],
        "rows": rows,
        "pictures": [{**p, "file": f"seurat/{p['name']}.webp"} for p in pictures],
    }
    for p in suite["pictures"]:
        assert (ROOT / "results" / version / p["file"]).exists(), p["file"]
    out = ROOT / "results" / version / "suites" / "seurat.json"
    out.write_text(json.dumps(suite, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(suite["agree"], counts)


if __name__ == "__main__":
    main(*sys.argv[1:])
