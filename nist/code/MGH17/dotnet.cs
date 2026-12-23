// NIST's MGH17: nonlinear regression. MGH17.csv has NIST's numbers.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("MGH17.csv");
var x = bl.Col(data, "x");
// The model is written in BioLang: the engine calls it for every point.
var model = bl.Eval("|x, b| b[0] + b[1]*exp(-x*b[3]) + b[2]*exp(-x*b[4])").ValueOrThrow();

double[][] starts = [[0.5, 1.5, -1.0, 0.01, 0.02], [50.0, 150.0, -100.0, 1.0, 2.0]];
foreach (var start in starts)
{
    var fit = bl.Nls(x, bl.Col(data, "y"), model, Wire.From(start));
    Console.WriteLine($"parameters {fit["params"]!.ToJsonString()}");
    Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
    Console.WriteLine($"residual sum of squares {fit["rss"]!.ToJsonString()}");
}
