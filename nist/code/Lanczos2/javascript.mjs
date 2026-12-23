// NIST's Lanczos2: nonlinear regression. Lanczos2.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Lanczos2.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0]*Math.exp(-b[1]*x) + b[2]*Math.exp(-b[3]*x) + b[4]*Math.exp(-b[5]*x);

for (const start of [[0.5, 0.7, 3.6, 4.2, 4.0, 6.3], [1.2, 0.3, 5.6, 5.5, 6.5, 7.6]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
