// NIST's Misra1c: nonlinear regression. Misra1c.csv has NIST's numbers.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("Misra1c.csv");
var x = bl.Col(data, "x");
// The model is written in BioLang: the engine calls it for every point.
var model = bl.Eval("|x, b| b[0] * (1 - (1 + 2*b[1]*x)**(-0.5))").ValueOrThrow();

double[][] starts = [[600.0, 0.0002], [500.0, 0.0001]];
foreach (var start in starts)
{
    var fit = bl.Nls(x, bl.Col(data, "y"), model, Wire.From(start));
    Console.WriteLine($"parameters {fit["params"]!.ToJsonString()}");
    Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
    Console.WriteLine($"residual sum of squares {fit["rss"]!.ToJsonString()}");
}
