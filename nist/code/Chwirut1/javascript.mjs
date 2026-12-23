// NIST's Chwirut1: nonlinear regression. Chwirut1.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Chwirut1.csv");
const x = bl.col(data, "x");
const model = (x, b) => Math.exp(-b[0]*x) / (b[1] + b[2]*x);

for (const start of [[0.15, 0.008, 0.01], [0.1, 0.01, 0.02]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
