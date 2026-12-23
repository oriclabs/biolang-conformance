# Reads each file of jobs.txt with the Python package and saves the rows as JSON.
import json
import biolang as bl

SAM = ["qname", "flag", "rname", "pos", "mapq", "cigar", "rnext", "pnext", "tlen", "seq", "qual"]
bl.eval(open("variants.bl", encoding="utf-8").read())


def rows(kind, path, reference):
    if kind == "vcf":
        return bl.call("variant_rows", bl.read_vcf(path))
    table = {"sam": bl.read_sam, "bam": bl.read_bam, "fasta": bl.read_fasta, "fastq": bl.read_fastq}[kind](path) if kind != "cram" else bl.read_cram(path, {"reference": reference})
    if kind in ("sam", "bam", "cram"):
        table = bl.select(table, *SAM)
    return {"columns": list(table.columns), "rows": [list(r.values()) for r in table.to_dicts()]}


for line in open("jobs.txt", encoding="utf-8"):
    kind, path, out, reference = line.rstrip("\n").split("\t")
    try:
        result = {"rows": rows(kind, path, reference)}
    except bl.BioLangError as e:
        result = {"error": str(e)}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, default=str)
