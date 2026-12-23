// NIST's Longley: linear regression. Longley.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Longley.csv");
const fit = bl.lm("y ~ x1 + x2 + x3 + x4 + x5 + x6", data);

console.log("coefficients", ...fit.coefficients);
console.log("standard errors", ...fit.std_errors);
console.log("R squared", fit.r_squared);
console.log("F statistic", fit.f_statistic);
