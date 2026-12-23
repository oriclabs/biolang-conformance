// NIST's Hahn1: nonlinear regression. Hahn1.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Hahn1.csv");
const x = bl.col(data, "x");
const model = (x, b) => (b[0] + b[1]*x + b[2]*x**2 + b[3]*x**3) / (1 + b[4]*x + b[5]*x**2 + b[6]*x**3);

for (const start of [[1.0, -0.1, 0.005, -1e-06, -0.005, 0.0001, -1e-07], [10.0, -1.0, 0.05, -1e-05, -0.05, 0.001, -1e-06]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
