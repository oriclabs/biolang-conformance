// NIST's NoInt2: linear regression. NoInt2.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("NoInt2.csv");
const fit = bl.lm("y ~ x - 1", data);

console.log("coefficients", ...fit.coefficients);
console.log("standard errors", ...fit.std_errors);
console.log("R squared", fit.r_squared);
