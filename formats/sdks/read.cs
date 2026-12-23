// Reads each file of jobs.txt with the NuGet package and saves the rows as JSON.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
bl.Eval(File.ReadAllText("variants.bl")).ValueOrThrow();
foreach (var line in File.ReadAllText("jobs.txt").Trim().Split('\n'))
{
    var job = line.Split('\t');
    var result = new JsonObject();
    try { result["rows"] = Rows(job[0], job[1], job[3])?.DeepClone(); }
    catch (BioLangException e) { result["error"] = e.Message; }
    File.WriteAllText(job[2], result.ToJsonString());
}

JsonNode? Rows(string kind, string path, string reference)
{
    if (kind == "vcf") return bl.Call("variant_rows", bl.ReadVcf(path)).ValueOrThrow();
    var table = kind switch
    {
        "sam" => bl.ReadSam(path),
        "bam" => bl.ReadBam(path),
        "cram" => bl.ReadCram(path, new JsonObject { ["reference"] = reference }),
        "fasta" => bl.ReadFasta(path),
        _ => bl.ReadFastq(path),
    };
    return kind is "sam" or "bam" or "cram"
        ? bl.Select(table, "qname", "flag", "rname", "pos", "mapq", "cigar", "rnext", "pnext", "tlen", "seq", "qual")
        : table;
}
