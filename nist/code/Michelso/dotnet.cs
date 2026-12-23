// NIST's Michelso: summary statistics. Michelso.csv has NIST's numbers.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("Michelso.csv");
var y = bl.Col(data, "y")!;
var m = (double)bl.Mean(y)!;
var d = y.AsArray().Select(v => (double)v! - m).ToArray();
var products = d.Skip(1).Zip(d, (a, b) => a * b).ToArray();
var squares = d.Select(v => v * v).ToArray();

Console.WriteLine($"mean {m:R}");
Console.WriteLine($"standard deviation {bl.Stdev(y)}");
Console.WriteLine($"autocorrelation {(double)bl.Sum(Wire.From(products))! / (double)bl.Sum(Wire.From(squares))!:R}");
