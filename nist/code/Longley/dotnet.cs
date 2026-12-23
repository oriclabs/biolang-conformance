// NIST's Longley: linear regression. Longley.csv has NIST's numbers.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("Longley.csv");
var fit = bl.Lm("y ~ x1 + x2 + x3 + x4 + x5 + x6", data)!;

Console.WriteLine($"coefficients {fit["coefficients"]!.ToJsonString()}");
Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
Console.WriteLine($"R squared {fit["r_squared"]!.ToJsonString()}");
Console.WriteLine($"F statistic {fit["f_statistic"]!.ToJsonString()}");
