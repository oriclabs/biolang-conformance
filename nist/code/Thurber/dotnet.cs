// NIST's Thurber: nonlinear regression. Thurber.csv has NIST's numbers.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("Thurber.csv");
var x = bl.Col(data, "x");
// The model is written in BioLang: the engine calls it for every point.
var model = bl.Eval("|x, b| (b[0] + b[1]*x + b[2]*x**2 + b[3]*x**3) / (1 + b[4]*x + b[5]*x**2 + b[6]*x**3)").ValueOrThrow();

double[][] starts = [[1300.0, 1500.0, 500.0, 75.0, 1.0, 0.4, 0.05], [1000.0, 1000.0, 400.0, 40.0, 0.7, 0.3, 0.03]];
foreach (var start in starts)
{
    var fit = bl.Nls(x, bl.Col(data, "y"), model, Wire.From(start));
    Console.WriteLine($"parameters {fit["params"]!.ToJsonString()}");
    Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
    Console.WriteLine($"residual sum of squares {fit["rss"]!.ToJsonString()}");
}
