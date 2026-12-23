import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { build, changes } from "./build.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const pages = build(), drafts = build({ drafts: true });
const results = (file) => JSON.parse(readFileSync(join(here, "../results", file), "utf8"));

test("every link inside the site leads somewhere", () => {
  for (const pages of [build(), drafts]) for (const [path, text] of pages) {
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

const DRAFT = "1.10.0";

test("a draft is not in the site that is published", () => {
  assert.ok(results(`${DRAFT}/summary.json`).draft);
  for (const [path, text] of pages) {
    assert.ok(!path.startsWith(DRAFT), path);
    if (path.endsWith(".html")) assert.ok(!/BioLang 1\.10|\/1\.10|[Dd]raft:|noindex/.test(text), path);
  }
  const workflow = readFileSync(join(here, "../.github/workflows/site.yml"), "utf8");
  assert.ok(!workflow.includes("--drafts"));
});

test("built with drafts, every page of one says so, and the front page stays the release", () => {
  const own = [...drafts].filter(([path]) => path.startsWith(`${DRAFT}/`) && path.endsWith(".html"));
  assert.ok(own.length > 60);
  for (const [path, text] of own) {
    assert.ok(text.includes("<strong>Draft: BioLang 1.10 is not released.</strong>"), path);
    assert.ok(text.includes('<meta name="robots" content="noindex">') && !text.includes('rel="canonical"'), path);
    assert.ok(text.includes("<title>Draft: ") && !text.includes('class="run"') && !text.includes("The released program"), path);
  }
  assert.match(drafts.get("index.html"), /<h1>Conformance of BioLang 1\.9\.2<\/h1>/);
  assert.ok(!drafts.get("index.html").includes("noindex"));
});

test("a draft counts what its rows say and names what was not measured", () => {
  const readme = readFileSync(join(here, `../results/${DRAFT}/README.md`), "utf8");
  for (const id of ["alignment-files", "variant-files", "sequence-files", "validate", "intervals", "genome"]) {
    const s = results(`${DRAFT}/suites/${id}.json`), last = s.rows.map((r) => r.at(-1));
    const pass = last.filter((c) => c === "Pass").length, not = last.filter((c) => /^(Fail|Differs)/.test(c)).length;
    assert.ok(s.agree.startsWith(`${pass} of ${pass + not} `), id);
    assert.ok(readme.includes(s.agree), id);
    for (const row of s.rows) assert.equal(row.length, s.columns.length, id);
  }
  const front = drafts.get(`${DRAFT}/index.html`);
  for (const title of ["Rosalind problems", "The same files through every SDK and the browser", "NIST datasets in every language"]) {
    assert.ok(front.includes(`<th scope="row">${title}</th>`), title);
  }
});

test("the interval tests added for a draft also pass with the release, as its page says", () => {
  const lines = (file) => readFileSync(join(here, "../results", file), "utf8").trim().split(/\r?\n/);
  const passes = (file) => lines(file).filter((l) => l.endsWith("pass,a function and a few lines"));
  assert.deepEqual(passes(`${DRAFT}/intervals-1.9.2-same-tests-windows-x86_64.csv`), passes(`${DRAFT}/intervals-windows-x86_64.csv`));
  assert.ok(drafts.get(`${DRAFT}/changes/index.html`).includes(`The ${passes(`${DRAFT}/intervals-windows-x86_64.csv`).length} tests that were not run`));
});

test("what changed is counted from both results", () => {
  const suite = (id, a, b) => { const s = (rows) => ({ id, area: "File formats", rows }); return [{ version: "2", suites: [s(b)] }, { version: "1", suites: [s(a)] }]; };
  const [x] = changes(...suite("f", [["a", "Fail: x"], ["b", "Pass"], ["c", "Not run"], ["d", "Pass"], ["e", "Refused"]], [["a", "Pass"], ["b", "Fail: y"], ["c", "Pass"], ["d", "Pass"], ["e", "Read without an error"]]));
  assert.deepEqual([x.fixed, x.worse, x.added, x.changed.length], [1, 2, 1, 4]);
  assert.throws(() => changes(...suite("f", [["a", "Pass"]], [["b", "Pass"]])));
});
