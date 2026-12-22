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
  assert.equal(pages.get("1.9.2/nist/index.html").match(/<section>/g).length, 58);
});

test("the totals of a suite are those of its cases, and every failure is explained", () => {
  const suite = (id) => JSON.parse(readFileSync(join(here, `../results/1.9.2/suites/${id}.json`), "utf8"));
  const passes = (s, column) => s.rows.filter((r) => r[column] === "Pass").length;
  const documentation = suite("documentation");
  assert.deepEqual([1, 2].map((c) => `${passes(documentation, c)} of ${documentation.rows.length} with each`), [documentation.agree, documentation.agree]);
  assert.equal(`${passes(suite("rosalind"), 2)} of 276 answers`, suite("rosalind").agree);
  const samples = suite("samples").rows.flat().filter((c) => c === "Pass").length;
  assert.equal(`${samples} of ${samples} runs`, suite("samples").agree);
  for (const id of ["documentation", "rosalind", "samples", "tasks"]) {
    const s = suite(id);
    assert.equal(s.rows.filter((r) => r.some((c) => /^Fail/.test(c))).length, s.failures.length, id);
    for (const row of s.rows) assert.equal(row.length, s.columns.length, `${id} ${JSON.stringify(row[0])}`);
  }
});
