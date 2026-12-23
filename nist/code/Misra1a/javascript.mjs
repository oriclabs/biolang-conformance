// NIST's Misra1a: nonlinear regression. Misra1a.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Misra1a.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0] * (1 - Math.exp(-b[1]*x));

for (const start of [[250.0, 0.0005], [500.0, 0.0001]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
