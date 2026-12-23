// NIST's AtmWtAg: one-way analysis of variance. AtmWtAg.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("AtmWtAg.csv");
const groups = ["group1", "group2"];
const result = bl.anova(groups.map((g) => bl.col(data, g)));

console.log("degrees of freedom between", result.df_between);
console.log("degrees of freedom within", result.df_within);
console.log("sum of squares between", result.ss_between);
console.log("sum of squares within", result.ss_within);
console.log("F statistic", result.f_statistic);
console.log("R squared", result.eta_squared);
