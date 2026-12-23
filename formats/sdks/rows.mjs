// What a file holds, read with the npm package: the same code in Node and the browser.
const SAM = ["qname", "flag", "rname", "pos", "mapq", "cigar", "rnext", "pnext", "tlen", "seq", "qual"];

export function rows(bl, kind, path, reference) {
  if (kind === "vcf") return [...bl.callValue("variant_rows", [bl.readVcf(path)])]
    .map((row) => [...row].map((x) => (typeof x === "number" && !Number.isFinite(x) ? String(x) : x))); // JSON has no infinity
  let table = { sam: () => bl.readSam(path), bam: () => bl.readBam(path), cram: () => bl.readCram(path, { reference }),
    fasta: () => bl.readFasta(path), fastq: () => bl.readFastq(path) }[kind]();
  if (["sam", "bam", "cram"].includes(kind)) table = bl.select(table, ...SAM);
  const records = table.toRows();
  const columns = kind === "fasta" ? ["id", "description", "seq"] : kind === "fastq" ? ["id", "description", "seq", "quality"] : SAM;
  return { columns, rows: records.map((r) => columns.map((c) => (r[c] !== null && typeof r[c] === "object" ? String(r[c].data ?? r[c]) : r[c]))) };
}
