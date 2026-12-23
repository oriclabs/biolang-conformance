// NIST's Bennett5: nonlinear regression. Bennett5.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Bennett5.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0] * (b[1] + x)**(-1/b[2]);

for (const start of [[-1500.0, 45.0, 0.85], [-2000.0, 50.0, 0.8]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
