// NIST's Nelson: nonlinear regression. Nelson.csv has NIST's numbers.
// NIST fits the logarithm of y, the column log_y.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("Nelson.csv");
var x1 = bl.Col(data, "x1")!.AsArray();
var x2 = bl.Col(data, "x2")!.AsArray();
var x = new JsonArray([.. x1.Select((v, i) => new JsonArray((double)v!, (double)x2[i]!))]);
// The model is written in BioLang: the engine calls it for every point.
var model = bl.Eval("|x, b| b[0] - b[1]*x[0] * exp(-b[2]*x[1])").ValueOrThrow();

double[][] starts = [[2.5, 5e-09, -0.05], [2.0, 0.0001, -0.01]];
foreach (var start in starts)
{
    var fit = bl.Nls(x, bl.Col(data, "log_y"), model, Wire.From(start));
    Console.WriteLine($"parameters {fit["params"]!.ToJsonString()}");
    Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
    Console.WriteLine($"residual sum of squares {fit["rss"]!.ToJsonString()}");
}
