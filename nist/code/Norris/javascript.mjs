// NIST's Norris: linear regression. Norris.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Norris.csv");
const fit = bl.lm(bl.col(data, "x"), bl.col(data, "y"));

console.log("coefficients", fit.intercept, fit.slope);
console.log("standard error of the slope", fit.std_error);
console.log("R squared", fit.r_squared);
