// NIST's SmLs07: one-way analysis of variance. SmLs07.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("SmLs07.csv");
const groups = ["group1", "group2", "group3", "group4", "group5", "group6", "group7", "group8", "group9"];
const result = bl.anova(groups.map((g) => bl.col(data, g)));

console.log("degrees of freedom between", result.df_between);
console.log("degrees of freedom within", result.df_within);
console.log("sum of squares between", result.ss_between);
console.log("sum of squares within", result.ss_within);
console.log("F statistic", result.f_statistic);
console.log("R squared", result.eta_squared);
