// NIST's BoxBOD: nonlinear regression. BoxBOD.csv has NIST's numbers.
// From the second start nls stops with an error: it finds no answer there.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("BoxBOD.csv");
var x = bl.Col(data, "x");
// The model is written in BioLang: the engine calls it for every point.
var model = bl.Eval("|x, b| b[0] * (1 - exp(-b[1]*x))").ValueOrThrow();

double[][] starts = [[100.0, 0.75], [1.0, 1.0]];
foreach (var start in starts)
{
    var fit = bl.Nls(x, bl.Col(data, "y"), model, Wire.From(start));
    Console.WriteLine($"parameters {fit["params"]!.ToJsonString()}");
    Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
    Console.WriteLine($"residual sum of squares {fit["rss"]!.ToJsonString()}");
}
