// NIST's Kirby2: nonlinear regression. Kirby2.csv has NIST's numbers.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("Kirby2.csv");
var x = bl.Col(data, "x");
// The model is written in BioLang: the engine calls it for every point.
var model = bl.Eval("|x, b| (b[0] + b[1]*x + b[2]*x**2) / (1 + b[3]*x + b[4]*x**2)").ValueOrThrow();

double[][] starts = [[1.5, -0.15, 0.0025, -0.0015, 2e-05], [2.0, -0.1, 0.003, -0.001, 1e-05]];
foreach (var start in starts)
{
    var fit = bl.Nls(x, bl.Col(data, "y"), model, Wire.From(start));
    Console.WriteLine($"parameters {fit["params"]!.ToJsonString()}");
    Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
    Console.WriteLine($"residual sum of squares {fit["rss"]!.ToJsonString()}");
}
