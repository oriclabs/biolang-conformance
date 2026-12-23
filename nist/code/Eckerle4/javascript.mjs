// NIST's Eckerle4: nonlinear regression. Eckerle4.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("Eckerle4.csv");
const x = bl.col(data, "x");
const model = (x, b) => (b[0]/b[1]) * Math.exp(-0.5 * ((x - b[2])/b[1])**2);

for (const start of [[1.5, 5.0, 450.0], [1.0, 10.0, 500.0]]) {
  const fit = bl.nls(x, bl.col(data, "y"), model, start);
  console.log("parameters", ...fit.params);
  console.log("standard errors", ...fit.std_errors);
  console.log("residual sum of squares", fit.rss);
}
