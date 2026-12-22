#!/usr/bin/env node
// Builds conformance.biolang.dev from results/: a report for each release, the
// newest one also as the front page, and a page with every NIST score.
//
//   node site/build.mjs [folder]      default: site/dist
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "..");
const GITHUB = "https://github.com/oriclabs/biolang-conformance";
const PLATFORMS = { "linux-x86_64": "Linux", "windows-x86_64": "Windows", "macos-aarch64": "macOS" };

const html = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const read = (path) => JSON.parse(readFileSync(path, "utf8"));
const day = (d) => new Date(`${d}T00:00:00Z`).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
const list = (words) => (words.length < 2 ? words.join("") : `${words.slice(0, -1).join(", ")} and ${words.at(-1)}`);
const later = (a, b) => b.localeCompare(a, "en", { numeric: true });
const same = (values, what) => {
  if (new Set(values).size !== 1) throw new Error(`the platforms differ in ${what}: ${values}`);
  return values[0];
};
const head = (names) => `<thead><tr>${names.map(([name, kind]) => `<th scope="col"${kind ? ` class="${kind}"` : ""}>${name}</th>`).join("")}</tr></thead>`;

const HOW = {
  "Summary statistics": "<code>mean</code> and <code>stdev</code>. The lag-1 autocorrelation is worked out in BioLang code.",
  "One-way ANOVA": "<code>anova</code>. SmLs07 to SmLs09 have 13 leading digits in common, so the subtraction leaves only three or four for any program that uses ordinary double precision.",
  "Linear regression": "<code>lm</code>. It always fits an intercept, so the two lines through the origin, NoInt1 and NoInt2, are worked out in BioLang code.",
  "Nonlinear regression": "<code>nls</code>, from both of NIST's starting points. NIST gives 11 digits here, so 11 is the most a score can be.",
};

function shell(title, description, path, body) {
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${html(title)}</title><meta name="description" content="${html(description)}"><link rel="icon" href="/favicon.svg">
<link rel="canonical" href="https://conformance.biolang.dev${path}">
<script src="/design/theme.js"></script>
<link rel="stylesheet" href="/design/tokens.css"><link rel="stylesheet" href="/design/base.css"><link rel="stylesheet" href="/site.css"></head>
<body><a class="skip" href="#view">Skip to the content</a>
<header class="top"><a class="brand" href="/"><img src="/favicon.svg" alt="" width="26" height="26">BioLang Conformance</a><a href="https://biolang.dev/">BioLang</a><a href="https://biolang.dev/docs/">Docs</a><a href="https://samples.biolang.dev/">Samples</a><a href="${GITHUB}">GitHub</a><button id="theme" type="button" hidden>Dark</button></header>
<main id="view">
${body}
</main>
<footer class="dim">BioLang is made by ORIC Labs. The scripts and results here are under the <a href="${GITHUB}/blob/main/LICENSE">MIT licence</a>.</footer>
<script src="/site.js"></script></body></html>
`;
}

function release(version) {
  const folder = join(root, "results", version);
  const runs = Object.entries(PLATFORMS).map(([id, name]) => ({ id, name, file: join(folder, `nist-${id}.json`) }))
    .filter((r) => existsSync(r.file)).map((r) => ({ ...r, report: read(r.file) }));
  if (!runs.length) throw new Error(`no NIST results for ${version}`);
  same([version, ...runs.map((r) => r.report.biolang)], "version");
  // One dataset with its report from each platform.
  const datasets = runs[0].report.datasets.map((d, i) => {
    const all = runs.map((r) => r.report.datasets[i]);
    same(all.map((x) => x.dataset + x.sha256 + x.checks.map((c) => c.quantity)), d.dataset);
    const scores = all.flatMap((x, at) => x.checks.filter((c) => c.digits !== null).map((c) => ({ ...c, platform: runs[at].name })));
    const lowest = scores.reduce((a, b) => (b.digits < a.digits ? b : a));
    return { ...d, all, lowest, status: all.every((x) => x.status === "pass") ? "Pass" : "Fail", refused: all.some((x) => x.checks.some((c) => c.status === "refused")) };
  });
  return { version, folder, runs, datasets, suites: [...new Set(datasets.map((d) => d.suite))], summary: read(join(folder, "summary.json")) };
}

const anchor = (d) => d.dataset.toLowerCase();

function reportPage(r, versions, path) {
  const { version, runs, datasets, suites, summary } = r;
  const at = `/${version}/`;
  const passed = datasets.filter((d) => d.status === "Pass").length;
  const names = runs.map((x) => x.name);
  const link = ([to, text]) => `<a href="${/^(https:|#)/.test(to) ? to : at + to}">${text}</a>`;
  const rows = [
    { what: "Statistics", with: "NIST Statistical Reference Datasets", agree: `${passed} of ${datasets.length} datasets`, how: `The released program, on ${list(names)}, ${day(runs.map((x) => x.report.date).sort().at(-1))}.`, links: [["nist/", "Every score"]] },
    ...summary.evidence,
  ];
  const failing = runs.reduce((n, x) => n + x.report.checks.fail, 0);
  const table = (suite) => `<h3>${suite}</h3>
<p class="dim">${HOW[suite]}</p>
<div class="scroll" tabindex="0" role="region" aria-label="${suite}"><table class="results">
${head([["Dataset"], ["Observations", "number"], ["Lowest score", "number"], ["Pass mark", "number"], ["Where"], ["Result"]])}<tbody>
${datasets.filter((d) => d.suite === suite).map((d) => `<tr><th scope="row"><a href="${at}nist/#${anchor(d)}">${d.dataset}</a></th><td class="number dim">${d.observations.toLocaleString("en-US")}</td><td class="number">${d.lowest.digits.toFixed(1)}</td><td class="number dim">${d.lowest.required}</td><td class="dim">${html(d.lowest.quantity)}, ${d.lowest.platform}</td><td>${d.status}${d.refused ? `, <a href="#refused">far start refused</a>` : ""}</td></tr>`).join("\n")}
</tbody></table></div>`;
  const others = versions.filter((v) => v !== version);
  return shell(`Conformance of BioLang ${version}`, `BioLang ${version} against NIST's certified statistics, Biopython and Bioconductor: every score, the failures, what is not tested, and how to run it yourself.`, path, `<h1>Conformance of BioLang ${version}</h1>
<p>What BioLang ${version} answers, compared with answers that do not come from BioLang: values certified by NIST, and the results of Biopython and Bioconductor.</p>
<p class="dim">We ran these tests ourselves. NIST certifies its reference values. It has not reviewed or certified BioLang, and neither has anyone else.</p>
${others.length ? `<p>Other releases: ${others.map((v) => `<a href="/${v}/">${v}</a>`).join(", ")}</p>` : ""}
<h2 id="results">Results</h2>
<table class="summary">${head([["What"], ["Compared with"], ["Agree"], ["How it was run"]])}<tbody>
${rows.map((x) => `<tr><th scope="row">${x.what}</th><td class="dim">${x.with}</td><td class="agree">${x.agree}</td><td class="dim">${x.how} ${x.links.map(link).join(", ")}</td></tr>`).join("\n")}
</tbody></table>
${summary.failures.length ? `<h2 id="failure">${summary.failures.length === 1 ? "The one that failed" : "What failed"}</h2>\n${summary.failures.map((f) => `<p>${f}</p>`).join("\n")}` : ""}
<h2 id="untested">Not tested yet</h2>
<ul>${summary.untested.map((u) => `<li>${u}</li>`).join("")}</ul>
<h2 id="nist">NIST datasets</h2>
<p>NIST's <a href="https://www.itl.nist.gov/div898/strd/">Statistical Reference Datasets</a> exist to test statistics software. A score is the number of digits that agree with the certified value, at most 15. The tables show the lowest score of each dataset on any system. Pass marks were set in the release's tests, before these runs.</p>
<p>${runs.map((x) => `On ${x.name}, ${x.report.checks.pass} results agree and ${x.report.checks.fail || "none"} fail${x.report.checks.fail === 1 ? "s" : ""} (<a href="${at}nist-${x.id}.csv">CSV</a>, <a href="${at}nist-${x.id}.json">JSON</a>).`).join(" ")} The systems differ in the last digits, because their mathematical functions do.</p>
${suites.map(table).join("\n")}
<h3 id="refused">The two refused fits</h3>
<p>NIST gives a far and a near starting point for each nonlinear dataset. From the far one, BoxBOD leads to a flat region and MGH10 finds no minimum in 1,000 steps. <code>nls</code> stops with an error that says so and returns no fit. It solves both from the near one.</p>
<h2 id="run">Run it yourself</h2>
<p><a href="https://biolang.dev/docs/getting-started/index.html">Install BioLang ${version}</a>, download <a href="/nist.py">nist.py</a> and run it with Python 3.9 or later. It fetches the datasets, needs no packages and takes under a minute.</p>
<pre tabindex="0"><code>python nist.py</code></pre>
<p>The datasets, the script and all results are <a href="${GITHUB}">on GitHub</a>. A result that differs from ours is worth <a href="${GITHUB}/issues">reporting</a>.</p>`);
}

function scoresPage(r) {
  const { version, runs, datasets } = r;
  const value = (v) => (v === null ? "" : html(v));
  const section = (d) => `<h2 id="${anchor(d)}">${d.dataset}</h2>
<p class="dim">${d.suite}, ${d.observations.toLocaleString("en-US")} observations. <a href="${GITHUB}/blob/main/nist/data/${d.file}">NIST's file</a></p>
<div class="scroll" tabindex="0" role="region" aria-label="${d.dataset}"><table class="results">
${head([["Quantity"], ["Values", "number"], ["Pass mark", "number"], ...runs.map((x) => [`Score, ${x.name}`, "number"]), ["Certified", "number"], [`BioLang, ${runs[0].name}`, "number"]])}<tbody>
${d.checks.map((c, i) => `<tr><th scope="row">${html(c.quantity)}</th><td class="number dim">${c.values || ""}</td><td class="number dim">${value(c.required)}</td>${d.all.map((x) => `<td class="number">${x.checks[i].digits === null ? (x.checks[i].status === "refused" ? "refused" : x.checks[i].status) : x.checks[i].digits.toFixed(2)}</td>`).join("")}<td class="number dim">${value(c.certified)}</td><td class="number">${value(c.got)}</td></tr>`).join("\n")}
</tbody></table></div>`;
  return shell(`Every NIST score of BioLang ${version}`, `Each quantity of the 58 NIST Statistical Reference Datasets: the certified value, what BioLang ${version} gives, and the digits that agree.`, `/${version}/nist/`, `<p><a href="/${version}/">Conformance of BioLang ${version}</a></p>
<h1>Every NIST score of BioLang ${version}</h1>
<p>One row for each quantity. Where a quantity has several values, such as the coefficients of a model, the row shows the one that agrees least. A score is the number of digits that agree.</p>
${datasets.map(section).join("\n")}`);
}

/** Every file of the site: its path and its text, or the file to copy. */
export function build() {
  const versions = readdirSync(join(root, "results")).sort(later);
  const pages = new Map();
  for (const version of versions) {
    const r = release(version);
    if (version === versions[0]) pages.set("index.html", reportPage(r, versions, "/"));
    pages.set(`${version}/index.html`, reportPage(r, versions, version === versions[0] ? "/" : `/${version}/`));
    pages.set(`${version}/nist/index.html`, scoresPage(r));
    for (const f of readdirSync(r.folder)) if (/\.(csv|txt)$|^nist-.*\.json$/.test(f)) pages.set(`${version}/${f}`, readFileSync(join(r.folder, f), "utf8").replace(/\r\n/g, "\n"));
  }
  pages.set("nist.py", readFileSync(join(root, "nist/nist.py"), "utf8").replace(/\r\n/g, "\n"));
  pages.set("404.html", shell("Not found", "This page does not exist.", "/", `<h1>There is no page here</h1><p><a href="/">See the newest results</a></p>`));
  pages.set("robots.txt", "User-agent: *\nAllow: /\n");
  return pages;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const out = resolve(process.argv[2] || join(here, "dist"));
  rmSync(join(here, "dist"), { recursive: true, force: true });
  for (const [path, text] of build()) {
    mkdirSync(dirname(join(out, path)), { recursive: true });
    writeFileSync(join(out, path), text);
  }
  for (const own of ["site.css", "site.js", "favicon.svg", "design"]) cpSync(join(here, own), join(out, own), { recursive: true });
  console.log(`built ${out}`);
}
