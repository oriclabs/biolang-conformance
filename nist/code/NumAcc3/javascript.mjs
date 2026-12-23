// NIST's NumAcc3: summary statistics. NumAcc3.csv has NIST's numbers.
import { BioLang } from "biolang";

const bl = await BioLang.create();
const data = bl.readCsv("NumAcc3.csv");
const y = bl.col(data, "y");
const m = bl.mean(y);
const d = [...y].map((v) => v - m);
const products = d.slice(1).map((v, i) => v * d[i]);

console.log("mean", m);
console.log("standard deviation", bl.stdev(y));
console.log("autocorrelation", bl.sum(products) / bl.sum(d.map((v) => v * v)));
