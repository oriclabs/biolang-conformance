// NIST's SmLs03: one-way analysis of variance. SmLs03.csv has NIST's numbers.
using System.Text.Json.Nodes;
using BioLang;

using var bl = new Session();
var data = bl.ReadCsv("SmLs03.csv");
string[] groups = ["group1", "group2", "group3", "group4", "group5", "group6", "group7", "group8", "group9"];
var result = bl.Anova(new JsonArray([.. groups.Select(g => bl.Col(data, g)?.DeepClone())]))!;

Console.WriteLine($"degrees of freedom between {result["df_between"]!.ToJsonString()}");
Console.WriteLine($"degrees of freedom within {result["df_within"]!.ToJsonString()}");
Console.WriteLine($"sum of squares between {result["ss_between"]!.ToJsonString()}");
Console.WriteLine($"sum of squares within {result["ss_within"]!.ToJsonString()}");
Console.WriteLine($"F statistic {result["f_statistic"]!.ToJsonString()}");
Console.WriteLine($"R squared {result["eta_squared"]!.ToJsonString()}");
