// NIST's Thurber: nonlinear regression. Thurber.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Thurber.csv");
const x = bl.col(data, "x");
const model = (x, b) => (b[0] + b[1]*x + b[2]*x**2 + b[3]*x**3) / (1 + b[4]*x + b[5]*x**2 + b[6]*x**3);

for (const start of [[1300.0, 1500.0, 500.0, 75.0, 1.0, 0.4, 0.05], [1000.0, 1000.0, 400.0, 40.0, 0.7, 0.3, 0.03]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
