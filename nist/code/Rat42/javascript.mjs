// NIST's Rat42: nonlinear regression. Rat42.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Rat42.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0] / (1 + Math.exp(b[1] - b[2]*x));

for (const start of [[75.0, 2.5, 0.07], [100.0, 1.0, 0.1]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
