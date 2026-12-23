// NIST's Nelson: nonlinear regression. Nelson.csv has NIST's numbers.
// NIST fits the logarithm of y, the column log_y.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Nelson.csv");
const x2 = bl.col(data, "x2");
const x = [...bl.col(data, "x1")].map((v, i) => [v, x2[i]]);
const model = (x, b) => b[0] - b[1]*x[0] * Math.exp(-b[2]*x[1]);

for (const start of [[2.5, 5e-09, -0.05], [2.0, 0.0001, -0.01]]) {
  const fit = bl.nls(x, bl.col(data, "log_y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
