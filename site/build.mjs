#!/usr/bin/env node
// Builds conformance.biolang.dev from results/: an overview of each release,
// the newest one also as the front page, and a page for each suite.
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
  const passed = datasets.filter((d) => d.status === "Pass").length;
  const nist = {
    id: "nist", area: "Statistics", title: "NIST datasets", with: "NIST's certified values", agree: `${passed} of ${datasets.length} datasets`,
    about: `NIST's <a href="https://www.itl.nist.gov/div898/strd/">Statistical Reference Datasets</a> exist to test statistics software: means, ANOVA, linear and nonlinear regression.`,
    how: `The released program, on ${list(runs.map((x) => x.name))}, ${day(runs.map((x) => x.report.date).sort().at(-1))}. ${runs.map((x) => `${x.name}: ${x.report.checks.pass} results agree, ${x.report.checks.fail || "none"} fail.`).join(" ")}`,
    links: [...runs.flatMap((x) => [[`nist-${x.id}.csv`, `${x.name} CSV`], [`nist-${x.id}.json`, `${x.name} JSON`]]), ["https://github.com/oriclabs/biolang-conformance/tree/main/nist", "Data and script"]],
    failures: runs.flatMap((x) => x.report.datasets.filter((d) => d.status !== "pass").map((d) => `${d.dataset} on ${x.name}.`)),
  };
  const suites = [nist, ...readdirSync(join(folder, "suites")).sort().map((f) => read(join(folder, "suites", f)))];
  for (const x of suites) if (!AREAS.includes(x.area)) throw new Error(`${x.id}: no area ${x.area}`);
  return { version, folder, runs, datasets, suites, summary: read(join(folder, "summary.json")) };
}

const anchor = (d) => d.dataset.toLowerCase();
const AREAS = ["Statistics", "Algorithms", "Language", "SDKs", "File formats", "Variants"];
const linker = (at) => ([to, text]) => `<a href="${/^(https:|#)/.test(to) ? to : at + to}">${text}</a>`;

/** The other releases: the same suite where they have it, else their front page. */
const switcher = (r, all, id) => all.length < 2 ? "" : `<nav class="releases" aria-label="Release">Release ${all.map((x) => x.version === r.version
  ? `<b aria-current="page">${x.version}</b>` : `<a href="/${x.version}/${id && x.suites.some((s) => s.id === id) ? `${id}/` : ""}">${x.version}</a>`).join(" ")}</nav>`;

function reportPage(r, all, path) {
  const { version, suites, summary } = r;
  const area = (name) => {
    const rows = [
      ...suites.filter((s) => s.area === name).map((s) => `<tr><th scope="row"><a href="/${version}/${s.id}/">${s.title}</a></th><td class="dim">${s.with}</td><td class="agree">${s.agree}</td></tr>`),
      ...summary.untested.filter((u) => u.area === name).map((u) => `<tr><th scope="row">${u.title}</th><td class="dim">${u.with}</td><td class="dim">Not tested yet</td></tr>`),
    ];
    return rows.length ? `<tbody><tr class="area"><th colspan="3" scope="rowgroup">${name}</th></tr>\n${rows.join("\n")}\n</tbody>` : "";
  };
  const failed = suites.filter((s) => s.failures.length);
  return shell(`Conformance of BioLang ${version}`, `BioLang ${version} against NIST's certified statistics, Biopython, Bioconductor and Rosalind: every result, the failures, and what is not tested.`, path, `<h1>Conformance of BioLang ${version}</h1>
${switcher(r, all)}
<p>What BioLang ${version} answers, compared with answers that do not come from BioLang. Open a row for every case, how it was run, and the files.</p>
<p class="dim">We ran these tests ourselves. NIST certifies its reference values. It has not reviewed or certified BioLang, and neither has anyone else.</p>
<table class="summary">${head([["Tested"], ["Compared with"], ["Agree"]])}
${AREAS.map(area).join("\n")}</table>
<h2 id="failures">Failures</h2>
${failed.length ? failed.map((s) => s.failures.map((f) => `<p><a href="/${version}/${s.id}/">${s.title}</a>: ${f}</p>`).join("\n")).join("\n") : "<p>None.</p>"}
<h2 id="run">Run it yourself</h2>
<p>The NIST datasets need only <a href="https://biolang.dev/docs/getting-started/index.html">BioLang ${version}</a> and Python 3.9 or later. Download <a href="/nist.py">nist.py</a>, which fetches the data and takes under a minute:</p>
<pre tabindex="0"><code>python nist.py</code></pre>
<p>All results are <a href="${GITHUB}">on GitHub</a>. One that differs from ours is worth <a href="${GITHUB}/issues">reporting</a>.</p>`);
}

/** What every suite's page starts with. */
const opening = (r, all, s) => `<p><a href="/${r.version}/">Conformance of BioLang ${r.version}</a></p>
<h1>${s.title}</h1>
${switcher(r, all, s.id)}
<p>${s.about}</p>
<dl><dt>Agree</dt><dd class="agree">${s.agree}</dd><dt>Compared with</dt><dd>${s.with}</dd><dt>Run</dt><dd>${s.how}</dd><dt>Files</dt><dd>${s.links.map(linker(`/${r.version}/`)).join(", ")}</dd></dl>
${s.failures.length ? `<h2 id="failures">Failures</h2>\n${s.failures.map((f) => `<p>${f}</p>`).join("\n")}` : ""}`;

function suitePage(r, all, s) {
  const isFail = (row) => row.some((c) => /^Fail/.test(c));
  const rows = [...s.rows].sort((a, b) => isFail(b) - isFail(a));
  const cell = (c) => (c.href ? `<a href="${html(c.href)}">${html(c.text)}</a>` : html(c));
  const look = (c) => (c === "Pass" ? "" : /^Fail/.test(c) ? ' class="fail"' : ' class="dim"');
  return shell(`${s.title}, BioLang ${r.version}`, `${s.title}: BioLang ${r.version} compared with ${s.with}. ${s.agree} agree.`, `/${r.version}/${s.id}/`, `${opening(r, all, s)}
<h2 id="cases">Every case</h2>
<div class="find" data-for="table" hidden></div>
<div class="scroll" tabindex="0" role="region" aria-label="Every case"><table class="results" id="table">
${head(s.columns.map((c) => [c]))}<tbody>
${rows.map((row) => `<tr${isFail(row) ? " data-fail" : ""}><th scope="row">${cell(row[0])}</th>${row.slice(1).map((c) => `<td${look(c)}>${cell(c)}</td>`).join("")}</tr>`).join("\n")}
</tbody></table></div>`);
}

function nistPage(r, all, s) {
  const { version, runs, datasets } = r;
  const value = (v) => (v === null ? "" : html(v));
  const table = (suite) => `<h3>${suite}</h3>
<p class="dim">${HOW[suite]}</p>
<div class="scroll" tabindex="0" role="region" aria-label="${suite}"><table class="results">
${head([["Dataset"], ["Observations", "number"], ["Lowest score", "number"], ["Pass mark", "number"], ["Where"], ["Result"]])}<tbody>
${datasets.filter((d) => d.suite === suite).map((d) => `<tr><th scope="row"><a href="#${anchor(d)}">${d.dataset}</a></th><td class="number dim">${d.observations.toLocaleString("en-US")}</td><td class="number">${d.lowest.digits.toFixed(1)}</td><td class="number dim">${d.lowest.required}</td><td class="dim">${html(d.lowest.quantity)}, ${d.lowest.platform}</td><td${d.status === "Pass" ? "" : ' class="fail"'}>${d.status}${d.refused ? `, <a href="#refused">far start refused</a>` : ""}</td></tr>`).join("\n")}
</tbody></table></div>`;
  const section = (d) => `<section><h3 id="${anchor(d)}">${d.dataset}</h3>
<p class="dim">${d.suite}, ${d.observations.toLocaleString("en-US")} observations. <a href="${GITHUB}/blob/main/nist/data/${d.file}">NIST's file</a></p>
<div class="scroll" tabindex="0" role="region" aria-label="${d.dataset}"><table class="results">
${head([["Quantity"], ["Values", "number"], ["Pass mark", "number"], ...runs.map((x) => [`Score, ${x.name}`, "number"]), ["Certified", "number"], [`BioLang, ${runs[0].name}`, "number"]])}<tbody>
${d.checks.map((c, i) => `<tr><th scope="row">${html(c.quantity)}</th><td class="number dim">${c.values || ""}</td><td class="number dim">${value(c.required)}</td>${d.all.map((x) => `<td class="number">${x.checks[i].digits === null ? x.checks[i].status : x.checks[i].digits.toFixed(2)}</td>`).join("")}<td class="number dim">${value(c.certified)}</td><td class="number">${value(c.got)}</td></tr>`).join("\n")}
</tbody></table></div></section>`;
  return shell(`${s.title}, BioLang ${version}`, `The 58 NIST Statistical Reference Datasets: each certified value, what BioLang ${version} gives, and the digits that agree.`, `/${version}/nist/`, `${opening(r, all, s)}
<h2 id="datasets">The lowest score of each dataset</h2>
<p>A score is the number of digits that agree with the certified value, at most 15. Pass marks were set in the release's tests, before these runs. The systems differ in the last digits, because their mathematical functions do.</p>
${[...new Set(datasets.map((d) => d.suite))].map(table).join("\n")}
<h3 id="refused">The two refused fits</h3>
<p>NIST gives a far and a near starting point for each nonlinear dataset. From the far one, BoxBOD leads to a flat region and MGH10 finds no minimum in 1,000 steps. <code>nls</code> stops with an error that says so and returns no fit. It solves both from the near one.</p>
<h2 id="scores">Every score</h2>
<p>One row for each quantity. Where a quantity has several values, such as the coefficients of a model, the row shows the one that agrees least.</p>
${datasets.map(section).join("\n")}`);
}

/** Every file of the site: its path and its text, or the file to copy. */
export function build() {
  const versions = readdirSync(join(root, "results")).sort(later);
  const pages = new Map();
  const all = versions.map(release);
  for (const r of all) {
    const newest = r === all[0];
    if (newest) pages.set("index.html", reportPage(r, all, "/"));
    pages.set(`${r.version}/index.html`, reportPage(r, all, newest ? "/" : `/${r.version}/`));
    for (const s of r.suites) pages.set(`${r.version}/${s.id}/index.html`, s.rows ? suitePage(r, all, s) : nistPage(r, all, s));
    for (const f of readdirSync(r.folder)) if (/\.(csv|txt)$|^nist-.*\.json$/.test(f)) pages.set(`${r.version}/${f}`, readFileSync(join(r.folder, f), "utf8").replace(/\r\n/g, "\n"));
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
