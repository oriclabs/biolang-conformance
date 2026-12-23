// NIST's Rat43: nonlinear regression. Rat43.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Rat43.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0] / ((1 + Math.exp(b[1] - b[2]*x))**(1/b[3]));

for (const start of [[700.0, 5.0, 0.75, 1.3], [100.0, 10.0, 1.0, 1.0]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
