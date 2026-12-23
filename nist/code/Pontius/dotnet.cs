// NIST's Pontius: linear regression. Pontius.csv has NIST's numbers.
// Its columns x2 and on are the powers of x.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("Pontius.csv");
var fit = bl.Lm("y ~ x + x2", data)!;

Console.WriteLine($"coefficients {fit["coefficients"]!.ToJsonString()}");
Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
Console.WriteLine($"R squared {fit["r_squared"]!.ToJsonString()}");
Console.WriteLine($"F statistic {fit["f_statistic"]!.ToJsonString()}");
