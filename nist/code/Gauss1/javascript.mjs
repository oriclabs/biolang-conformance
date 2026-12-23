// NIST's Gauss1: nonlinear regression. Gauss1.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Gauss1.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0]*Math.exp(-b[1]*x) + b[2]*Math.exp(-((x - b[3])**2) / b[4]**2) + b[5]*Math.exp(-((x - b[6])**2) / b[7]**2);

for (const start of [[94.0, 0.0105, 99.0, 63.0, 25.0, 71.0, 180.0, 20.0], [97.0, 0.009, 100.0, 65.0, 20.0, 70.0, 178.0, 16.5]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
