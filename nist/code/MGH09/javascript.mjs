// NIST's MGH09: nonlinear regression. MGH09.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("MGH09.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0] * (x**2 + x*b[1]) / (x**2 + x*b[2] + b[3]);

for (const start of [[0.25, 0.39, 0.415, 0.39], [25.0, 39.0, 41.5, 39.0]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
