// NIST's BoxBOD: nonlinear regression. BoxBOD.csv has NIST's numbers.
// From the second start nls stops with an error: it finds no answer there.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("BoxBOD.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0] * (1 - Math.exp(-b[1]*x));

for (const start of [[100.0, 0.75], [1.0, 1.0]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
