// NIST's Roszman1: nonlinear regression. Roszman1.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Roszman1.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0] - b[1]*x - Math.atan(b[2] / (x - b[3])) / Math.PI;

for (const start of [[0.2, -5e-06, 1200.0, -150.0], [0.1, -1e-05, 1000.0, -100.0]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
