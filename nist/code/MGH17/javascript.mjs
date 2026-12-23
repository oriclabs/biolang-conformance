// NIST's MGH17: nonlinear regression. MGH17.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("MGH17.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0] + b[1]*Math.exp(-x*b[3]) + b[2]*Math.exp(-x*b[4]);

for (const start of [[0.5, 1.5, -1.0, 0.01, 0.02], [50.0, 150.0, -100.0, 1.0, 2.0]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
