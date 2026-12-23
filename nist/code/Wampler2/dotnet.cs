// NIST's Wampler2: linear regression. Wampler2.csv has NIST's numbers.
// Its columns x2 and on are the powers of x.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("Wampler2.csv");
var fit = bl.Lm("y ~ x + x2 + x3 + x4 + x5", data)!;

Console.WriteLine($"coefficients {fit["coefficients"]!.ToJsonString()}");
Console.WriteLine($"standard errors {fit["std_errors"]!.ToJsonString()}");
Console.WriteLine($"R squared {fit["r_squared"]!.ToJsonString()}");
