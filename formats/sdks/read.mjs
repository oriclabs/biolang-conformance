// Reads each file of jobs.txt with the npm package in Node and saves the rows as JSON.
import { readFileSync, writeFileSync } from "node:fs";
import { BioLang } from "biolang";
import { rows } from "./rows.mjs";

const bl = await BioLang.create();
bl.run(readFileSync("variants.bl", "utf8"));
for (const line of readFileSync("jobs.txt", "utf8").trim().split("\n")) {
  const [kind, path, out, reference] = line.split("\t");
  let result;
  try { result = { rows: rows(bl, kind, path, reference) }; } catch (e) { result = { error: e.message }; }
  writeFileSync(out, JSON.stringify(result));
}
