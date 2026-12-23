// NIST's ENSO: nonlinear regression. ENSO.csv has NIST's numbers.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("ENSO.csv");
var x = bl.Col(data, "x");
// The model is written in BioLang: the engine calls it for every point.
var model = bl.Eval("|x, b| b[0] + b[1]*cos(2*3.141592653589793*x/12) + b[2]*sin(2*3.141592653589793*x/12) + b[4]*cos(2*3.141592653589793*x/b[3]) + b[5]*sin(2*3.141592653589793*x/b[3]) + b[7]*cos(2*3.141592653589793*x/b[6]) + b[8]*sin(2*3.141592653589793*x/b[6])").ValueOrThrow();

double[][] starts = [[10.0, 3.0, 0.5, 44.0, -1.5, 0.5, 26.0, -0.1, 1.5], [11.0, 3.0, 0.5, 40.0, -0.7, -1.3, 25.0, -0.3, 1.4]];
foreach (var start in starts)
{
    var fit = bl.Nls(x, bl.Col(data, "y"), model, Wire.From(start));
    Console.WriteLine($"parameters {fit["params"]!.ToJsonString()}");
    Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
    Console.WriteLine($"residual sum of squares {fit["rss"]!.ToJsonString()}");
}
