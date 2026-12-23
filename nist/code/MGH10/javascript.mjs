// NIST's MGH10: nonlinear regression. MGH10.csv has NIST's numbers.
// From the second start nls stops with an error: it finds no answer there.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("MGH10.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0] * Math.exp(b[1] / (x + b[2]));

for (const start of [[0.02, 4000.0, 250.0], [2.0, 400000.0, 25000.0]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
