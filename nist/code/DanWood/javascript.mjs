// NIST's DanWood: nonlinear regression. DanWood.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("DanWood.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0] * x**b[1];

for (const start of [[0.7, 4.0], [1.0, 5.0]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
