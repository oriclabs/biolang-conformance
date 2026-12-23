// NIST's Gauss3: nonlinear regression. Gauss3.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Gauss3.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0]*Math.exp(-b[1]*x) + b[2]*Math.exp(-((x - b[3])**2) / b[4]**2) + b[5]*Math.exp(-((x - b[6])**2) / b[7]**2);

for (const start of [[96.0, 0.0096, 80.0, 110.0, 25.0, 74.0, 139.0, 25.0], [94.9, 0.009, 90.1, 113.0, 20.0, 73.8, 140.0, 20.0]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
