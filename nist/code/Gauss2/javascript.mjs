// NIST's Gauss2: nonlinear regression. Gauss2.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Gauss2.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0]*Math.exp(-b[1]*x) + b[2]*Math.exp(-((x - b[3])**2) / b[4]**2) + b[5]*Math.exp(-((x - b[6])**2) / b[7]**2);

for (const start of [[98.0, 0.0105, 103.0, 105.0, 20.0, 73.0, 150.0, 20.0], [96.0, 0.009, 103.0, 106.0, 18.0, 72.0, 151.0, 18.0]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
