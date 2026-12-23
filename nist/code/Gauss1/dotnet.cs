// NIST's Gauss1: nonlinear regression. Gauss1.csv has NIST's numbers.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("Gauss1.csv");
var x = bl.Col(data, "x");
// The model is written in BioLang: the engine calls it for every point.
var model = bl.Eval("|x, b| b[0]*exp(-b[1]*x) + b[2]*exp(-(x - b[3])**2 / b[4]**2) + b[5]*exp(-(x - b[6])**2 / b[7]**2)").ValueOrThrow();

double[][] starts = [[94.0, 0.0105, 99.0, 63.0, 25.0, 71.0, 180.0, 20.0], [97.0, 0.009, 100.0, 65.0, 20.0, 70.0, 178.0, 16.5]];
foreach (var start in starts)
{
    var fit = bl.Nls(x, bl.Col(data, "y"), model, Wire.From(start));
    Console.WriteLine($"parameters {fit["params"]!.ToJsonString()}");
    Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
    Console.WriteLine($"residual sum of squares {fit["rss"]!.ToJsonString()}");
}
