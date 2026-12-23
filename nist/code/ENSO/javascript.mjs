// NIST's ENSO: nonlinear regression. ENSO.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("ENSO.csv");
const x = bl.col(data, "x");
const model = (x, b) => b[0] + b[1]*Math.cos(2*Math.PI*x/12) + b[2]*Math.sin(2*Math.PI*x/12) + b[4]*Math.cos(2*Math.PI*x/b[3]) + b[5]*Math.sin(2*Math.PI*x/b[3]) + b[7]*Math.cos(2*Math.PI*x/b[6]) + b[8]*Math.sin(2*Math.PI*x/b[6]);

for (const start of [[10.0, 3.0, 0.5, 44.0, -1.5, 0.5, 26.0, -0.1, 1.5], [11.0, 3.0, 0.5, 40.0, -0.7, -1.3, 25.0, -0.3, 1.4]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
