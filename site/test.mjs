import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { build } from "./build.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const pages = build();

test("every link inside the site leads somewhere", () => {
  for (const [path, text] of pages) {
    if (!path.endsWith(".html")) continue;
    for (const [, to] of text.matchAll(/(?:href|src)="([^"]+)"/g)) {
      if (/^https:/.test(to)) continue;
      const [file, id] = to.split("#");
      const target = file === "" ? path : file.slice(1) + (file.endsWith("/") ? "index.html" : "");
      assert.ok(pages.has(target) || existsSync(join(here, target)), `${path} links to ${to}`);
      if (id) assert.ok(pages.get(target).includes(`id="${id}"`), `${path} links to ${to}`);
    }
  }
});

test("the front page is the newest release and says what its files say", () => {
  const report = JSON.parse(readFileSync(join(here, "../results/1.9.2/nist-linux-x86_64.json"), "utf8"));
  assert.equal(report.datasets.length, 58);
  assert.ok(pages.get("index.html").includes(`${report.datasets_passed} of 58 datasets`));
  for (const { dataset, checks } of report.datasets) {
    const page = pages.get(`1.9.2/nist/${dataset.toLowerCase()}/index.html`);
    assert.equal(page.match(/<details class="program"/g).length, 8, dataset);
    for (const c of checks) assert.ok(page.includes(c.got === null ? "Refused: " : `>${c.got}<`), `${dataset} ${c.quantity}`);
  }
  assert.ok(pages.get("index.html").includes("516 of 522 programs"));
});

test("the format, interval and genome suites count what their rows say", () => {
  for (const id of ["alignment-files", "variant-files", "sequence-files", "intervals", "genome"]) {
    const s = JSON.parse(readFileSync(join(here, `../results/1.9.2/suites/${id}.json`), "utf8"));
    const last = s.rows.map((r) => r.at(-1));
    const pass = last.filter((c) => c === "Pass").length, fail = last.filter((c) => /^Fail/.test(c)).length;
    assert.ok(s.agree.startsWith(`${pass} of ${pass + fail} `), `${id}: ${pass} of ${pass + fail}, says ${s.agree}`);
    assert.equal(s.failures.length > 0, fail > 0, id);
    for (const row of s.rows) assert.equal(row.length, s.columns.length, `${id} ${JSON.stringify(row[0])}`);
    assert.ok(readFileSync(join(here, "../results/1.9.2/README.md"), "utf8").includes(s.agree), id);
  }
});

test("every valid file is counted in every language", () => {
  const s = JSON.parse(readFileSync(join(here, "../results/1.9.2/suites/formats-sdks.json"), "utf8"));
  const cells = s.rows.flatMap((r) => r.slice(2));
  assert.equal(cells.length, 286 * 8);
  assert.equal(s.agree, `${cells.filter((c) => c === "Pass").length} of ${cells.length} readings`);
  assert.ok(readFileSync(join(here, "../results/1.9.2/README.md"), "utf8").includes(s.agree));
});

test("Rosalind programs show no line that is not on the list", () => {
  const masked = JSON.parse(readFileSync(join(here, "../results/1.9.2/rosalind-masked.json"), "utf8"));
  assert.equal(Object.keys(masked).length, 278);
  const safe = [/^$/, /^\u2588{24} \d+ lines? masked$/, /^# Rosalind: \w+ \S+ .+$/, /^# https:\/\/rosalind\.info\/problems\/\w+\/?$/,
    /^let \w+ = (\[?(\s*((dna|rna|protein)?"[^"{]*"|-?[\d.]+)\s*,?)+\]?)$/, /^\s*println\("(\\n)?(Result|Expected|Sample)[^"={\u2014]*"( \+ (result|str\(result\)))?\)$/, /^\s*assert result == (?!.*[{|]).+$/];
  for (const [id, { code, sha256, masked: lines }] of Object.entries(masked)) {
    assert.ok(lines > 0 && /^[0-9a-f]{64}$/.test(sha256), id);
    for (const line of code.split("\n")) assert.ok(safe.some((s) => s.test(line)), `${id}: ${line}`);
    assert.ok(pages.get(`1.9.2/rosalind/${id.split("/")[1].toLowerCase()}/index.html`).includes(sha256), id);
  }
});

test("the totals of a suite are those of its cases, and every failure is explained", () => {
  const suite = (id) => JSON.parse(readFileSync(join(here, `../results/1.9.2/suites/${id}.json`), "utf8"));
  const passes = (s, column) => s.rows.filter((r) => r[column] === "Pass").length;
  const documentation = suite("documentation");
  assert.deepEqual([1, 2].map((c) => `${passes(documentation, c)} of ${documentation.rows.length} with each`), [documentation.agree, documentation.agree]);
  assert.equal(`${passes(suite("rosalind"), 2)} of 275 answers`, suite("rosalind").agree);
  const samples = suite("samples").rows.flat().filter((c) => c === "Pass").length;
  assert.equal(`${samples} of ${samples} runs`, suite("samples").agree);
  for (const id of ["documentation", "rosalind", "samples", "tasks"]) {
    const s = suite(id);
    assert.equal(s.rows.filter((r) => r.some((c) => /^Fail/.test(c))).length, s.failures.length, id);
    for (const row of s.rows) assert.equal(row.length, s.columns.length, `${id} ${JSON.stringify(row[0])}`);
  }
});
