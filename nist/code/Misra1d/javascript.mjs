// NIST's Misra1d: nonlinear regression. Misra1d.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Misra1d.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0]*b[1]*x * ((1 + b[1]*x)**(-1));

for (const start of [[450.0, 0.0003], [500.0, 0.0001]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
