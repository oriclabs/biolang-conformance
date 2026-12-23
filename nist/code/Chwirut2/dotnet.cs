// NIST's Chwirut2: nonlinear regression. Chwirut2.csv has NIST's numbers.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("Chwirut2.csv");
var x = bl.Col(data, "x");
// The model is written in BioLang: the engine calls it for every point.
var model = bl.Eval("|x, b| exp(-b[0]*x) / (b[1] + b[2]*x)").ValueOrThrow();

double[][] starts = [[0.15, 0.008, 0.01], [0.1, 0.01, 0.02]];
foreach (var start in starts)
{
    var fit = bl.Nls(x, bl.Col(data, "y"), model, Wire.From(start));
    Console.WriteLine($"parameters {fit["params"]!.ToJsonString()}");
    Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
    Console.WriteLine($"residual sum of squares {fit["rss"]!.ToJsonString()}");
}
