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
  assert.ok(pages.get("index.html").includes("389 of 390 programs"));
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

test("JavaScript and BioLang come first, with what their Run buttons need", () => {
  const { datasets } = JSON.parse(readFileSync(join(here, "../results/1.9.2/nist-linux-x86_64.json"), "utf8"));
  for (const { dataset } of datasets) {
    const at = `1.9.2/nist/${dataset.toLowerCase()}/`, page = pages.get(`${at}index.html`);
    assert.deepEqual([...page.matchAll(/class="program" id="(\w+)"/g)].slice(0, 2).map((m) => m[1]), ["javascript", "biolang"], dataset);
    assert.equal(page.match(/<div class="run"/g).length, 2, dataset);
    for (const file of [`${dataset}.csv`, "biolang.bl", "javascript.run.mjs", "run.mjs"]) assert.ok(pages.has(at + file), at + file);
    assert.match(pages.get(`${at}javascript.run.mjs`), /from "\/packages\/biolang-1\.9\.2\/browser\.js"/, dataset);
    assert.equal(/unsafe|2<sup>53/.test(page.split('id="programs"')[1].split('class="programs"')[0]), ["Nelson", "MGH17", "BoxBOD"].includes(dataset), dataset);
  }
});

test("every row of a table of programs links to its code", () => {
  for (const [page, count, anchor] of [["nist", 58, "programs"], ["nist-sdks", 58, "programs"], ["rosalind", 278, "program"], ["rosalind-sdks", 65, "program"], ["rosalind-javascript", 277, "program"]]) {
    const links = [...pages.get(`1.9.2/${page}/index.html`).matchAll(/<td><a href="\/([^"#]+)#(\w+)" aria-label="(?:Masked code|Code) for/g)];
    assert.equal(links.length, count, page);
    for (const [, to, id] of links) { assert.equal(id, anchor); assert.ok(pages.get(`${to}index.html`).includes(`id="${id}"`), to); }
  }
});

test("Rosalind programs hide every call that does the work", () => {
  const masked = JSON.parse(readFileSync(join(here, "../results/1.9.2/rosalind-masked.json"), "utf8"));
  const plain = new Set(readFileSync(join(here, "../rosalind/mask.py"), "utf8").match(/PLAIN = set\("""([^"]+)"""/)[1].split(/\s+/));
  assert.equal(Object.keys(masked).length, 278);
  for (const [id, { code, sha256, masked: lines, sdks = {} }] of Object.entries(masked)) {
    assert.ok(lines > 0 && code.split("\u2588".repeat(12)).length === lines + 1 && /^[0-9a-f]{64}$/.test(sha256), id);
    const body = code.split("\n").filter((l) => !l.startsWith("#")).join("\n").replace(/"(?:[^"\\]|\\.)*"/g, '""');
    const own = new Set([...body.matchAll(/\b(?:fn|let) (\w+)/g)].map((m) => m[1]));
    for (const [, name] of body.matchAll(/(\w+)\(/g)) assert.ok(plain.has(name) || own.has(name), `${id} shows ${name}()`);
    for (const [lang, x] of Object.entries(sdks)) {
      if (!x.code) { assert.equal(x.result, "Fail"); continue; }
      const reading = new Set(readFileSync(join(here, "../rosalind/mask.py"), "utf8").match(/READING = \{([^}]+)\}/)[1].match(/\w+/g));
      assert.ok(x.masked > 0 && x.code.includes("\u2588"), `${id} ${lang}`);
      for (const [, name] of x.code.matchAll(lang === "go" ? /\bs\.([A-Z]\w*)/g : /\bbl[.$]([A-Za-z]\w*)/g)) assert.ok(reading.has(name.toLowerCase().replaceAll("_", "")), `${id} shows ${name} in ${lang}`);
    }
    assert.ok(pages.get(`1.9.2/rosalind/${id.split("/")[1].toLowerCase()}/index.html`).includes(sha256), id);
  }
});

test("the totals of a suite are those of its cases, and every failure is explained", () => {
  const suite = (id) => JSON.parse(readFileSync(join(here, `../results/1.9.2/suites/${id}.json`), "utf8"));
  const passes = (s, column) => s.rows.filter((r) => r[column] === "Pass").length;
  const documentation = suite("documentation");
  assert.deepEqual([1, 2].map((c) => `${passes(documentation, c)} of ${documentation.rows.length} with each`), [documentation.agree, documentation.agree]);
  assert.equal(`${passes(suite("rosalind"), 2)} of 275 answers`, suite("rosalind").agree);
  assert.match(pages.get("1.9.2/rosalind-javascript/index.html"), /class="agree">276 of 277 programs/);
  assert.match(pages.get("1.9.2/rosalind-sdks/index.html"), /class="agree">389 of 390 programs/);
  const samples = suite("samples").rows.flat().filter((c) => c === "Pass").length;
  assert.equal(`${samples} of ${samples} runs`, suite("samples").agree);
  for (const id of ["documentation", "rosalind", "samples", "tasks"]) {
    const s = suite(id);
    assert.equal(s.rows.filter((r) => r.some((c) => /^Fail/.test(c))).length, s.failures.length, id);
    for (const row of s.rows) assert.equal(row.length, s.columns.length, `${id} ${JSON.stringify(row[0])}`);
  }
});
