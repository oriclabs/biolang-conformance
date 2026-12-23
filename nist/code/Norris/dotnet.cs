// NIST's Norris: linear regression. Norris.csv has NIST's numbers.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("Norris.csv");
var fit = bl.Lm(bl.Col(data, "x"), bl.Col(data, "y"))!;

Console.WriteLine($"coefficients {fit["intercept"]!.ToJsonString()} {fit["slope"]!.ToJsonString()}");
Console.WriteLine($"standard error of the slope {fit["std_error"]!.ToJsonString()}");
Console.WriteLine($"R squared {fit["r_squared"]!.ToJsonString()}");
