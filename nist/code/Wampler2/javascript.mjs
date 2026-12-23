// NIST's Wampler2: linear regression. Wampler2.csv has NIST's numbers.
// Its columns x2 and on are the powers of x.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Wampler2.csv");
const fit = bl.lm("y ~ x + x2 + x3 + x4 + x5", data);

console.log("coefficients", ...fit.coefficients);
console.log("standard errors", ...fit.std_errors);
console.log("R squared", fit.r_squared);
