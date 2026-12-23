// NIST's Kirby2: nonlinear regression. Kirby2.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Kirby2.csv");
const x = bl.col(data, "x");
const model = (x, b) => (b[0] + b[1]*x + b[2]*x**2) / (1 + b[3]*x + b[4]*x**2);

for (const start of [[1.5, -0.15, 0.0025, -0.0015, 2e-05], [2.0, -0.1, 0.003, -0.001, 1e-05]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
