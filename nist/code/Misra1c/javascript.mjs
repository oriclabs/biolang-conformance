// NIST's Misra1c: nonlinear regression. Misra1c.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Misra1c.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0] * (1 - (1 + 2*b[1]*x)**(-0.5));

for (const start of [[600.0, 0.0002], [500.0, 0.0001]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
