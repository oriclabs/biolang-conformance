// NIST's MGH10: nonlinear regression. MGH10.csv has NIST's numbers.
// From the second start nls stops with an error: it finds no answer there.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("MGH10.csv");
var x = bl.Col(data, "x");
// The model is written in BioLang: the engine calls it for every point.
var model = bl.Eval("|x, b| b[0] * exp(b[1] / (x + b[2]))").ValueOrThrow();

double[][] starts = [[0.02, 4000.0, 250.0], [2.0, 400000.0, 25000.0]];
foreach (var start in starts)
{
    var fit = bl.Nls(x, bl.Col(data, "y"), model, Wire.From(start));
    Console.WriteLine($"parameters {fit["params"]!.ToJsonString()}");
    Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
    Console.WriteLine($"residual sum of squares {fit["rss"]!.ToJsonString()}");
}
