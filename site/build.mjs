#!/usr/bin/env node
// Builds conformance.biolang.dev from results/: an overview of each release,
// the newest one also as the front page, and a page for each suite. It gets the
// npm packages in packages.json for the Run buttons.
//
//   node site/build.mjs [folder] [--drafts]      default: site/dist
//
// Results whose summary.json says "draft" are of a version that is not released.
// They are built only with --drafts, never for the published site.
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "..");
const GITHUB = "https://github.com/oriclabs/biolang-conformance";
const PLATFORMS = { "linux-x86_64": "Linux", "windows-x86_64": "Windows", "macos-aarch64": "macOS", "linux-aarch64": "Linux on ARM64" };

const html = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const read = (path) => JSON.parse(readFileSync(path, "utf8"));
// The npm packages the Run buttons use: release and hash. A release without one has no Run buttons.
const PACKAGES = read(join(here, "packages.json"));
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
  "Linear regression": "<code>lm</code>. NoInt1 and NoInt2 are lines through the origin: <code>y ~ x - 1</code>.",
  "Nonlinear regression": "<code>nls</code>, from both of NIST's starting points. NIST gives 11 digits here, so 11 is the most a score can be.",
};

// The languages of nist/code/, their names and the name of each one's program.
// The browser runs the JavaScript one.
const LANGUAGES = { biolang: ["BioLang", "biolang.bl"], python: ["Python", "python.py"], r: ["R", "r.R"], javascript: ["JavaScript", "javascript.mjs"], browser: ["Browser", null], dotnet: [".NET", "dotnet.cs"], go: ["Go", "go.go"], dart: ["Dart", "dart.dart"], c: ["C", "c.c"] };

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
  const summary = read(join(folder, "summary.json")), { draft } = summary;
  // A build before a release still prints the number of the last one: a draft says which.
  same([draft ? draft.prints : version, ...runs.map((r) => r.report.biolang)], "version");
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
    how: `${draft ? `A build that is not released, engine commit ${draft.commit}` : "The released program"}, on ${list(runs.map((x) => x.name))}, ${day(runs.map((x) => x.report.date).sort().at(-1))}. ${runs.map((x) => `${x.name}: ${x.report.checks.pass} results agree, ${x.report.checks.fail || "none"} fail.`).join(" ")}`,
    links: [...runs.flatMap((x) => [[`nist-${x.id}.csv`, `${x.name} CSV`], [`nist-${x.id}.json`, `${x.name} JSON`]]), ["https://github.com/oriclabs/biolang-conformance/tree/main/nist", "Data and script"]],
    failures: runs.flatMap((x) => x.report.datasets.filter((d) => d.status !== "pass").map((d) => `${d.dataset} on ${x.name}.`)),
  };
  const programs = nistPrograms(version, folder);
  const suites = [nist, ...(programs ? [programs.suite] : []), ...readdirSync(join(folder, "suites")).sort().map((f) => read(join(folder, "suites", f)))];
  for (const x of suites) if (!AREAS.includes(x.area)) throw new Error(`${x.id}: no area ${x.area}`);
  const masked = join(folder, "rosalind-masked.json");
  const rosalind = existsSync(masked) ? read(masked) : {};
  const place = (key) => [{ text: key.split("/")[1], href: `/${version}/rosalind/${key.split("/")[1].toLowerCase()}/#program` }, key.split("/")[0]];
  const inJavascript = Object.entries(rosalind).filter(([, x]) => x.sdks?.javascript);
  const main = suites.find((s) => s.id === "rosalind");
  if (main && inJavascript.length) {
    const passed = inJavascript.filter(([, x]) => x.sdks.javascript.result === "Pass");
    main.rest = `JavaScript: ${passed.length} of ${inJavascript.length} programs`;
    main.about += ` The JavaScript column covers every problem but MEME. ${passed.filter(([, x]) => x.sdks.javascript.biolang).length} of its programs call the BioLang package. The others are plain JavaScript, where BioLang has no function for the problem or needs none, so they say nothing about the package.`;
    main.how += ` The JavaScript programs ran with the published npm package of ${version}, on Windows, 23 December 2026. The four that read NCBI or UniProt used recorded answers.`;
    main.failures = [...main.failures, "MPRT has no JavaScript program: the npm package of 1.9.2 has no UniProt reader."];
    const script = (row) => rosalind[`${row[1]}/${row[0].text}`]?.sdks?.javascript;
    main.columns = [...main.columns.slice(0, 2), "BioLang", "JavaScript"];
    main.rows = main.rows.map((row) => { const js = script(row); return [...row, !js ? "No program" : js.result === "Pass" && !js.biolang ? "Pass, without BioLang" : js.result]; });
  }
  const solved = Object.entries(rosalind).filter(([, x]) => x.sdks && Object.keys(x.sdks).length > 1);
  if (solved.length) {
    const langs = Object.keys(solved[0][1].sdks);
    const rows = solved.map(([key, x]) => [...place(key), ...langs.map((l) => x.sdks[l].result)]);
    const cells = rows.flatMap((row) => row.slice(2));
    suites.push({ id: "rosalind-sdks", area: "SDKs", title: "Rosalind problems through the SDKs", with: "Rosalind's published sample answers", agree: `${cells.filter((c) => c === "Pass").length} of ${cells.length} programs`,
      about: `${solved.length} of the <a href="/${version}/rosalind/">Rosalind problems</a>, those that BioLang's biology functions solve, in ${langs.length} languages. The others have a JavaScript program only. Open a problem for its programs, with their key lines masked.`,
      how: `The published packages of ${version}, on Windows, 23 December 2026. The four problems that read NCBI or UniProt used recorded answers.`,
      links: [["https://rosalind.info/", "Rosalind"]], failures: ["MPRT has no JavaScript program: the npm package of 1.9.2 has no UniProt reader."],
      columns: ["Problem", "Track", ...langs.map((l) => LANGUAGES[l][0])], rows });
  }
  return { version, folder, runs, datasets, programs, suites, rosalind, summary, draft };
}

/** The programs of nist/code/ in every language: their scores, and a suite of them. */
function nistPrograms(version, folder) {
  const runs = Object.entries(PLATFORMS).map(([id, name]) => ({ id, name, file: join(folder, `nist-sdks-${id}.json`) }))
    .filter((r) => existsSync(r.file)).map((r) => ({ ...r, report: read(r.file) }));
  if (!runs.length) return null;
  const failed = (lang, name) => runs.map((x) => x.report.languages[lang][name].find((c) => c.status === "fail")).find(Boolean);
  const names = Object.keys(runs[0].report.languages.biolang);
  const rows = names.map((name) => [{ href: `/${version}/nist/${name.toLowerCase()}/#programs`, text: name },
    ...Object.keys(LANGUAGES).map((lang) => { const f = failed(lang, name); return f ? "Fail" : "Pass"; })]);
  const cells = rows.flatMap((row) => row.slice(1));
  // What the values of a language have in common with BioLang's own, on every system.
  const values = (x, lang) => JSON.stringify(Object.values(x.report.languages[lang]).map((checks) => checks.map((c) => c.got)));
  const equal = Object.keys(LANGUAGES).filter((lang) => lang !== "biolang" && runs.every((x) => values(x, lang) === values(x, "biolang")));
  return { runs, suite: {
    id: "nist-sdks", area: "SDKs", title: "NIST datasets in every language", with: "NIST's certified values",
    agree: `${cells.filter((c) => c === "Pass").length} of ${cells.length} programs`,
    about: `One short program for each of the 58 datasets in each language, and the JavaScript ones again in a page in Chromium, with the same pass marks as the <a href="/${version}/nist/">NIST datasets</a>. Open a dataset for its programs, what they printed and their scores.${equal.length ? ` ${list(equal.map((l) => LANGUAGES[l][0]))} print exactly the values BioLang does.` : ""}`,
    how: `The published packages of ${version}, on ${list(runs.map((x) => x.name))}.`,
    links: [...runs.map((x) => [`nist-sdks-${x.id}.json`, `${x.name} JSON`]), [`${GITHUB}/tree/main/nist/code`, "Programs and data"], [`${GITHUB}/blob/main/nist/sdks.py`, "<code>sdks.py</code>"]],
    failures: read(join(folder, "summary.json")).nist_sdk_failures || [],
    columns: ["Dataset", ...Object.values(LANGUAGES).map(([name]) => name)], rows,
  } };
}

const anchor = (d) => d.dataset.toLowerCase();
const AREAS = ["Statistics", "Single cells", "Bioinformatics problems", "Language", "SDKs", "File formats", "Variants"];
const linker = (at) => ([to, text]) => `<a href="${/^(https:|#)/.test(to) ? to : at + to}">${text}</a>`;

/** The other releases: the same suite where they have it, else their front page. */
const switcher = (r, all, id) => all.length < 2 ? "" : `<nav class="releases" aria-label="Release">Release ${all.map((x) => x.version === r.version
  ? `<b aria-current="page">${x.version}${x.draft ? " (draft)" : ""}</b>` : `<a href="/${x.version}/${id && x.suites.some((s) => s.id === id) ? `${id}/` : ""}">${x.version}${x.draft ? " (draft)" : ""}</a>`).join(" ")}</nav>`;

function reportPage(r, all, path) {
  const { version, suites, summary, draft } = r;
  const area = (name) => {
    const rows = [
      ...suites.filter((s) => s.area === name).map((s) => `<tr><th scope="row"><a href="/${version}/${s.id}/">${s.title}</a></th><td class="dim">${s.with}</td><td class="agree">${s.agree}${s.rest ? `<br><span class="dim">${s.rest}</span>` : ""}</td></tr>`),
      ...summary.untested.filter((u) => u.area === name).map((u) => `<tr><th scope="row">${u.title}</th><td class="dim">${u.with}</td><td class="dim">${r.draft ? "Not measured" : "Not tested yet"}</td></tr>`),
    ];
    return rows.length ? `<tbody><tr class="area"><th colspan="3" scope="rowgroup">${name}</th></tr>\n${rows.join("\n")}\n</tbody>` : "";
  };
  const failed = suites.filter((s) => s.failures.length);
  return shell(`Conformance of BioLang ${version}`, `BioLang ${version} against NIST's certified statistics, Biopython, Bioconductor and Rosalind: every result, the failures, and what is not tested.`, path, `<h1>Conformance of BioLang ${version}</h1>
${switcher(r, all)}
<p>What BioLang ${version} answers, compared with answers that do not come from BioLang. Open a row for every case, how it was run, and the files.</p>${draft ? `\n<p><a href="/${version}/changes/">What changed since ${draft.since}</a></p>` : ""}
<p class="dim">We ran these tests ourselves. NIST certifies its reference values. It has not reviewed or certified BioLang, and neither has anyone else.</p>
<table class="summary">${head([["Tested"], ["Compared with"], ["Agree"]])}
${AREAS.map(area).join("\n")}</table>
<h2 id="failures">Failures</h2>
${failed.length ? failed.map((s) => s.failures.map((f) => `<p><a href="/${version}/${s.id}/">${s.title}</a>: ${f}</p>`).join("\n")).join("\n") : "<p>None.</p>"}
<h2 id="run">Run it yourself</h2>
${draft ? `<p>BioLang ${draft.name} cannot be installed yet. The scripts are <a href="${GITHUB}">on GitHub</a>.</p>` : `<p>The NIST datasets need only <a href="https://biolang.dev/docs/getting-started/index.html">BioLang ${version}</a> and Python 3.9 or later. Download <a href="/nist.py">nist.py</a>, which fetches the data and takes under a minute:</p>
<pre tabindex="0"><code>python nist.py</code></pre>
<p>All results are <a href="${GITHUB}">on GitHub</a>. One that differs from ours is worth <a href="${GITHUB}/issues">reporting</a>.</p>`}`);
}

/** What every suite's page starts with. */
const opening = (r, all, s) => `<p><a href="/${r.version}/">Conformance of BioLang ${r.version}</a></p>
<h1>${s.title}</h1>
${switcher(r, all, s.id)}
<p>${s.about}</p>
<dl><dt>Agree</dt><dd class="agree">${s.agree}${s.rest ? `<br><span class="dim">${s.rest}</span>` : ""}</dd><dt>Compared with</dt><dd>${s.with}</dd><dt>Run</dt><dd>${s.how}</dd><dt>Files</dt><dd>${s.links.map(linker(`/${r.version}/`)).join(", ")}</dd></dl>
${s.failures.length ? `<h2 id="failures">Failures</h2>\n${s.failures.map((f) => `<p>${f}</p>`).join("\n")}` : ""}`;

/** A link to the programs of a row, for the reader who came for the code. */
const codeLink = (href, name, text = "Code") => `<td><a href="${html(href)}" aria-label="${text} for ${html(name)}">${text}</a></td>`;

function suitePage(r, all, s) {
  const isFail = (row) => row.some((c) => /^(Fail|Differs)/.test(c));
  const rows = [...s.rows].sort((a, b) => isFail(b) - isFail(a));
  const cell = (c) => (c.href ? `<a href="${html(c.href)}">${html(c.text)}</a>` : html(c));
  // Suites whose cases have a page with programs: the last column goes to them.
  const code = { "nist-sdks": "Code", rosalind: "Masked code", "rosalind-sdks": "Masked code" }[s.id];
  const program = (c) => (code && c.href?.startsWith("/") ? codeLink(c.href.replace(/#.*/, "") + (s.id === "nist-sdks" ? "#programs" : "#program"), c.text, code) : code ? "<td></td>" : "");
  const look = (c) => (/^Pass/.test(c) ? "" : /^(Fail|Differs)/.test(c) ? ' class="fail"' : ' class="dim"');
  return shell(`${s.title}, BioLang ${r.version}`, `${s.title}: BioLang ${r.version} compared with ${s.with}. ${s.agree} agree.`, `/${r.version}/${s.id}/`, `${opening(r, all, s)}
<h2 id="cases">Every case</h2>
<div class="find" data-for="table" hidden></div>
<div class="scroll" tabindex="0" role="region" aria-label="Every case"><table class="results" id="table">
${head([...s.columns, ...(code ? ["Programs"] : [])].map((c) => [c]))}<tbody>
${rows.map((row) => `<tr${isFail(row) ? " data-fail" : ""}><th scope="row">${cell(row[0])}</th>${row.slice(1).map((c) => `<td${look(c)}${String(c).length > 50 ? ' style="white-space:normal;min-width:24rem"' : ""}>${cell(c)}</td>`).join("")}${program(row[0])}</tr>`).join("\n")}
</tbody></table></div>${s.pictures ? drawings(r, s) : ""}`);
}

/** Two drawings of each plot side by side. */
const drawings = (r, s) => `
<h2 id="pictures">The plots side by side</h2>
<p>Seurat's drawing is on the left, BioLang's on the right. The share is of pixels that differ by more than 100 of 255. Most are edges of letters, and dots that both spread at random. The data are from 10x Genomics (CC BY 4.0).</p>
${s.pictures.map((p) => `<figure><figcaption>${html(p.name)}: ${html(p.percent)}% of the pixels differ. ${html(p.data)}</figcaption><img src="/${r.version}/${html(p.file)}" width="${p.width}" height="${p.height}" loading="lazy" alt="${html(p.name)} drawn by Seurat, left, and BioLang, right"></figure>`).join("\n")}`;

function nistPage(r, all, s) {
  const { version, runs, datasets } = r;
  const value = (v) => (v === null ? "" : html(v));
  const table = (suite) => `<h3>${suite}</h3>
<p class="dim">${HOW[suite]}</p>
<div class="scroll" tabindex="0" role="region" aria-label="${suite}"><table class="results">
${head([["Dataset"], ["Observations", "number"], ["Lowest score", "number"], ["Pass mark", "number"], ["Where"], ["Result"], ...(r.programs ? [["Programs"]] : [])])}<tbody>
${datasets.filter((d) => d.suite === suite).map((d) => `<tr id="${anchor(d)}"><th scope="row"><a href="/${version}/nist/${anchor(d)}/">${d.dataset}</a></th><td class="number dim">${d.observations.toLocaleString("en-US")}</td><td class="number">${d.lowest.digits.toFixed(1)}</td><td class="number dim">${d.lowest.required}</td><td class="dim">${html(d.lowest.quantity)}, ${d.lowest.platform}</td><td${d.status === "Pass" ? "" : ' class="fail"'}>${d.status}${d.refused ? `, <a href="#refused">far start refused</a>` : ""}</td>${r.programs ? codeLink(`/${version}/nist/${anchor(d)}/#programs`, d.dataset) : ""}</tr>`).join("\n")}
</tbody></table></div>`;
  return shell(`${s.title}, BioLang ${version}`, `The 58 NIST Statistical Reference Datasets: each certified value, what BioLang ${version} gives, and the digits that agree.`, `/${version}/nist/`, `${opening(r, all, s)}
<h2 id="datasets">The lowest score of each dataset</h2>
<p>Open a dataset for its values${r.programs ? " and the program in each of eight languages" : ""}. A score is the number of digits that agree with the certified value, at most 15. Pass marks were set in the release's tests, before these runs.${runs.length > 1 ? " The systems differ in the last digits, because their mathematical functions do." : ""}</p>
${[...new Set(datasets.map((d) => d.suite))].map(table).join("\n")}
<h3 id="refused">The two refused fits</h3>
<p>NIST gives a far and a near starting point for each nonlinear dataset. From the far one, BoxBOD leads to a flat region and MGH10 finds no minimum in 1,000 steps. <code>nls</code> stops with an error that says so and returns no fit. It solves both from the near one.</p>`);
}

/** A NIST dataset: what NIST certifies, what BioLang gives, and the programs. */
function datasetPage(r, d) {
  const { version, runs, programs } = r;
  const value = (v) => (v === null ? "" : html(v));
  const at = `/${version}/nist/${anchor(d)}/`;
  const source = (file) => readFileSync(join(root, "nist/code", d.dataset, file), "utf8").replace(/\r\n/g, "\n");
  let more = "";
  if (programs) {
    const of = (x, lang) => x.report.languages[lang][d.dataset];
    // The digits of a language, on the system that has fewer.
    const cell = (lang, quantity) => {
      const found = programs.runs.map((x) => of(x, lang).find((c) => c.quantity === quantity));
      if (found.some((c) => !c || c.status === "fail")) return `<td class="fail">Fail</td>`;
      if (found[0].status === "refused") return `<td class="dim">Refused</td>`;
      if (found[0].digits === null) return "<td>Pass</td>";
      return `<td class="number">${Math.min(...found.map((c) => c.digits)).toFixed(2)}</td>`;
    };
    const both = programs.runs.length > 1 ? ` Where ${list(programs.runs.map((x) => x.name))} differ, it is the lower number.` : "";
    const shown = programs.runs[0];
    // JavaScript and BioLang run in the browser, so they come first, with a Run button.
    const first = (lang) => ({ javascript: 0, biolang: 1 })[lang] ?? 2, runs = (lang) => first(lang) < 2 && PACKAGES[version];
    const stopped = of(shown, "javascript").some((c) => /unsafe JavaScript integer/.test(c.note)) ? `<p>JavaScript fails from one of the two starting points. On its way the fit asks the JavaScript model for a value that is a whole number above 2<sup>53</sup>, and the ${version} package refuses it instead of taking it as a decimal number. From the other start it gives NIST's values, and so does a model written in BioLang, <code>bl.evalValue("|x, b| ...")</code>.</p>\n` : "";
    more = `<h2 id="languages">Scores in every language</h2>
<p>The digits that agree with the certified value.${both}</p>
<div class="scroll" tabindex="0" role="region" aria-label="Scores in every language"><table class="results">
${head([["Quantity"], ["Pass mark", "number"], ...Object.entries(LANGUAGES).map(([lang, [name]]) => [`<a href="#${lang === "browser" ? "javascript" : lang}">${name}</a>`, "number"])])}<tbody>
${d.checks.map((c) => `<tr><th scope="row">${html(c.quantity)}</th><td class="number dim">${value(c.required)}</td>${Object.keys(LANGUAGES).map((lang) => cell(lang, c.quantity)).join("")}</tr>`).join("\n")}
</tbody></table></div>
<h2 id="programs">The programs</h2>
<p>These are the files that ran, unchanged, beside <a href="${GITHUB}/blob/main/nist/code/${d.dataset}/${d.dataset}.csv">${d.dataset}.csv</a>. <a href="https://biolang.dev/docs/getting-started/index.html">Install BioLang ${version}</a> or its package for your language, or run them all with <a href="${GITHUB}/blob/main/nist/sdks.py"><code>sdks.py</code></a>. The output is from ${shown.name}. The browser column is the JavaScript program in a page, in Chromium.</p>
${stopped}${tabs("Language", Object.entries(LANGUAGES).filter(([, [, file]]) => file).sort(([a], [b]) => first(a) - first(b)).map(([lang, [name, file]]) => ({ lang, name, body: `<pre tabindex="0"><code>${html(source(file).trimEnd())}</code></pre>
${runs(lang) ? `<div class="run" data-lang="${lang}" data-version="${version}" hidden></div>\n` : ""}<p class="dim">Recorded output</p>
<pre tabindex="0"><code>${html(shown.report.printed[lang][d.dataset])}</code></pre>` })))}`;
  }
  return shell(`${d.dataset}, NIST datasets, BioLang ${version}`, `NIST's ${d.dataset}: the certified values, what BioLang ${version} gives, and the program in every language.`, at, `<p><a href="/${version}/nist/">NIST datasets, BioLang ${version}</a></p>
<h1>${d.dataset}</h1>
<p>${d.suite}, ${d.observations.toLocaleString("en-US")} observations. <a href="${GITHUB}/blob/main/nist/data/${d.file}">NIST's file</a>${programs ? `, <a href="#programs">the code in every language</a>` : ""}</p>
<h2 id="values">Certified values and BioLang's</h2>
<p>Where a quantity has several values, such as the coefficients of a model, the row shows the one that agrees least.</p>
<div class="scroll" tabindex="0" role="region" aria-label="Certified values and BioLang's"><table class="results">
${head([["Quantity"], ["Values", "number"], ["Certified", "number"], [`BioLang, ${runs[0].name}`, "number"]])}<tbody>
${d.checks.map((c) => c.status === "refused" ? `<tr><th scope="row">${html(c.quantity)}</th><td colspan="3" class="dim">Refused: ${html(c.note)}</td></tr>` : `<tr><th scope="row">${html(c.quantity)}</th><td class="number dim">${c.values || ""}</td><td class="number dim">${value(c.certified)}</td><td class="number">${value(c.got)}</td></tr>`).join("\n")}
</tbody></table></div>
${more}`);
}

/** What a draft changes, worked out from its results and those of the release before it. */
const caseKey = (s, row) => row.slice(0, { intervals: 2, genome: 2 }[s.id] || 1).map((c) => c.text ?? c).join(": ");
const cases = (r, s) => new Map(s.id === "nist" ? r.datasets.map((d) => [d.dataset, d.status]) : s.rows.map((row) => [caseKey(s, row), row.at(-1)]));

export function changes(r, before) {
  const ids = [...new Set([...before.suites, ...r.suites].map((s) => s.id))];
  return ids.map((id) => {
    const [old, now] = [before, r].map((x) => x.suites.find((s) => s.id === id));
    if (!old || !now) return { id, old, now, changed: [], fixed: 0, worse: 0, added: 0 };
    const was = cases(before, old), is = cases(r, now);
    if (is.size !== was.size || [...is.keys()].some((k) => !was.has(k))) throw new Error(`${id}: the cases differ from those of ${before.version}`);
    const changed = [...is].filter(([k, x]) => x !== was.get(k)).map(([k, x]) => [k, was.get(k), x]);
    const count = (test) => changed.filter(([, a, b]) => test(a, b)).length;
    return { id, old, now, changed, fixed: count((a, b) => /^Fail/.test(a) && b === "Pass"), worse: count((a, b) => /^(Pass|Refused)$/.test(a) || (/^Fail/.test(b) && !/^Fail/.test(a))), added: count((a, b) => /^Not run/.test(a) && b === "Pass") };
  }).sort((a, b) => !a.now - !b.now || AREAS.indexOf((a.now || a.old).area) - AREAS.indexOf((b.now || b.old).area));
}

function changesPage(r, all, before) {
  const found = changes(r, before), [old, now] = [before, r].map((x) => x.version);
  const systems = (x) => list(x.runs.map((run) => run.name));
  const total = (s, no) => (s ? `<a href="/${s === no.old ? old : now}/${s.id}/">${s.agree}</a>${s.rest ? `<br><span class="dim">${s.rest}</span>` : ""}` : `<span class="dim">Not measured</span>`);
  const number = (x, n) => `<td class="number${n ? "" : " dim"}">${x.old && x.now ? n : ""}</td>`;
  return shell(`What changed from BioLang ${old} to ${now}`, `The results of BioLang ${now} beside those of ${old}, for every suite and every case that changed.`, `/${now}/changes/`, `<p><a href="/${now}/">Conformance of BioLang ${now}</a></p>
<h1>What changed since ${old}</h1>
<p>Worked out by a script from the results of both versions. ${old} was measured on ${systems(before)}, ${r.draft.name} only on ${systems(r)}.</p>
<div class="scroll" tabindex="0" role="region" aria-label="Every suite, before and after"><table>
${head([["Tested"], [old], [`${r.draft.name} (draft)`], ["Fixed", "number"], ["Worse", "number"], ["Newly run", "number"]])}<tbody>
${found.map((x) => `<tr><th scope="row">${x.changed.length ? `<a href="#${x.id}">${x.now.title}</a>` : (x.now || x.old).title}</th><td>${total(x.old, x)}</td><td>${total(x.now, x)}</td>${number(x, x.fixed)}${number(x, x.worse)}${number(x, x.added)}</tr>`).join("\n")}
</tbody></table></div>
<p class="dim">Fixed: failed before, passes now. Worse: passed before, or was refused as it should be, and does not now. Newly run: not run before, passes now.</p>
${found.filter((x) => x.changed.length).map((x) => `<h2 id="${x.id}">${x.now.title}</h2>
${r.summary.changes?.[x.id] ? `<p>${r.summary.changes[x.id].replaceAll("{added}", x.added)}</p>\n` : ""}<div class="scroll" tabindex="0" role="region" aria-label="${x.now.title}: what changed"><table class="results">
${head([["Case"], [old], [r.draft.name]])}<tbody>
${x.changed.map(([k, a, b]) => `<tr><th scope="row">${html(k)}</th><td class="${/^Fail/.test(a) ? "fail" : "dim"}">${html(a)}</td><td${/^Fail/.test(b) ? ' class="fail"' : ""}>${html(b)}</td></tr>`).join("\n")}
</tbody></table></div>`).join("\n")}`);
}

/** A page of a draft says so at its top, and search engines are told to leave it out. */
const asDraft = (page, { name, commit }) => page
  .replace("<title>", "<title>Draft: ")
  .replace(/<link rel="canonical"[^>]*>/, '<meta name="robots" content="noindex">')
  .replace('<main id="view">\n', `<main id="view">\n<p class="draft" role="note" style="border:1px solid var(--bl-border-strong);padding:.6rem .9rem"><strong>Draft: BioLang ${name} is not released.</strong> These are results of a build from engine commit ${commit}. They can change before the release.</p>\n`);

/** The npm package of a release, as published: its hash must be the one in packages.json. */
async function unpack(version, integrity, to) {
  const answer = await fetch(`https://registry.npmjs.org/biolang/-/biolang-${version}.tgz`);
  if (!answer.ok) throw new Error(`biolang ${version}: npm answered ${answer.status}`);
  const bytes = Buffer.from(await answer.arrayBuffer());
  const hash = `sha512-${createHash("sha512").update(bytes).digest("base64")}`;
  if (hash !== integrity) throw new Error(`biolang ${version}: the package is not the one in packages.json`);
  const work = mkdtempSync(join(tmpdir(), "biolang-"));
  try {
    writeFileSync(join(work, "package.tgz"), bytes);
    execFileSync("tar", ["-xzf", "package.tgz"], { cwd: work });
    // The browser's part: the modules, their licences and the WebAssembly build for the web.
    cpSync(join(work, "package"), to, { recursive: true, filter: (from) => !/[\\/]pkg-node$|\.d\.ts$/.test(from) });
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
}

/** Programs in several languages: a row of tabs with site.js, a list to open without it. */
const tabs = (label, programs) => `<div class="programs" data-label="${label}">
${programs.map(({ lang, name, body }, i) => `<details class="program" id="${lang}"${i === 0 ? " open" : ""}><summary>${name}</summary>
${body}</details>`).join("\n")}
</div>`;

/** A Rosalind problem: its result, and its program with the solution masked. */
function rosalindPage(r, all, s, row) {
  const [{ text: id, href }, track, result] = row, { code, sha256, masked, sdks = {} } = r.rosalind[`${track}/${id}`];
  const name = code.split("\n")[0].replace(/^# Rosalind: \w+ \S+ /, "");
  return shell(`${id}, Rosalind problems, BioLang ${r.version}`, `Rosalind's ${id}, ${name}, with BioLang ${r.version}: ${result}.`, `/${r.version}/rosalind/${id.toLowerCase()}/`, `<p><a href="/${r.version}/rosalind/">Rosalind problems, BioLang ${r.version}</a></p>
<h1>${html(name)}</h1>
<dl><dt>Problem</dt><dd><a href="${href}">${id} on Rosalind</a>, ${track}</dd><dt>Result</dt><dd${/^Fail/.test(result) ? ' class="fail"' : ""}>${html(result)}</dd><dt>Run</dt><dd>${s.again?.problems.includes(id) ? s.again.how : s.how}</dd></dl>
<h2 id="program">The program, with its key lines masked</h2>
<p>Rosalind asks that solutions stay private, so the lines that do most of the work are masked. Comments and tests that explain the method are left out. The rest is the program as it ran.${Object.keys(sdks).length ? ` The ${Object.keys(sdks).length === 1 ? "JavaScript program" : "SDK programs"} ran on Windows, 23 December 2026, with the published ${Object.keys(sdks).length === 1 ? "package" : "packages"}.${sdks.javascript?.biolang === false ? " The JavaScript program does not call BioLang." : ""}` : ""}</p>
${tabs("Language", [{ lang: "biolang", name: "BioLang", code, sha256, masked, result }, ...Object.entries(sdks).map(([lang, x]) => ({ lang, name: LANGUAGES[lang][0], ...x }))].map((x) => ({ lang: x.lang, name: x.name, body: x.code
    ? `<pre tabindex="0"><code>${html(x.code)}</code></pre>
<p class="dim">${html(x.result)}, ${x.masked} ${x.masked === 1 ? "line" : "lines"} masked. SHA-256 of the whole file: <code class="hash">${x.sha256}</code></p>`
    : `<p>There is no ${x.name} program for this problem: the ${r.version} package has no UniProt reader.</p>` })))}`);
}

/** Every file of the site: its path and its text, or the file to copy. */
export function build({ drafts = false } = {}) {
  const versions = readdirSync(join(root, "results")).sort(later);
  const pages = new Map();
  const all = versions.filter((v) => drafts || !read(join(root, "results", v, "summary.json")).draft).map(release);
  const front = all.find((r) => !r.draft);
  for (const r of all) {
    const newest = r === front;
    if (r.draft) {
      const before = all.slice(all.indexOf(r) + 1).find((x) => !x.draft);
      r.draft.since = before.version;
      // What the release before it has and the draft does not.
      r.summary.untested = before.suites.filter((s) => !r.suites.some((x) => x.id === s.id));
      pages.set(`${r.version}/changes/index.html`, changesPage(r, all, before));
    }
    if (newest) pages.set("index.html", reportPage(r, all, "/"));
    pages.set(`${r.version}/index.html`, reportPage(r, all, newest ? "/" : `/${r.version}/`));
    for (const s of r.suites) if (s.id === "rosalind" && Object.keys(r.rosalind).length) {
      s.rows = s.rows.map((row) => {
        const id = row[0].text.toLowerCase();
        pages.set(`${r.version}/rosalind/${id}/index.html`, rosalindPage(r, all, s, row));
        return [{ text: row[0].text, href: `/${r.version}/rosalind/${id}/` }, ...row.slice(1)];
      });
    }
    for (const s of r.suites) pages.set(`${r.version}/${s.id}/index.html`, s.rows ? suitePage(r, all, s) : nistPage(r, all, s));
    for (const d of r.datasets) {
      const at = `${r.version}/nist/${anchor(d)}/`;
      pages.set(`${at}index.html`, datasetPage(r, d));
      if (!r.programs || !PACKAGES[r.version]) continue;
      // What the Run buttons need: the same programs and data, the package's name replaced by its address.
      const own = (file) => readFileSync(join(root, "nist/code", d.dataset, file), "utf8").replace(/\r\n/g, "\n");
      const address = `/packages/biolang-${r.version}/browser.js`;
      pages.set(`${at}${d.dataset}.csv`, own(`${d.dataset}.csv`));
      pages.set(`${at}biolang.bl`, own("biolang.bl"));
      pages.set(`${at}javascript.run.mjs`, own("javascript.mjs").replace('from "biolang"', `from "${address}"`));
      pages.set(`${at}run.mjs`, `self.biolangPackage = "${address}";\nimport "/run/worker.mjs";\n`);
    }
    for (const s of r.suites) for (const p of s.pictures ?? []) pages.set(`${r.version}/${p.file}`, readFileSync(join(r.folder, p.file)));
    for (const f of readdirSync(r.folder)) if (/\.(csv|txt)$|^nist-.*\.json$/.test(f)) pages.set(`${r.version}/${f}`, readFileSync(join(r.folder, f), "utf8").replace(/\r\n/g, "\n"));
  }
  for (const r of all) if (r.draft) for (const [path, text] of pages) if (path.startsWith(`${r.version}/`) && path.endsWith(".html")) pages.set(path, asDraft(text, r.draft));
  pages.set("nist.py", readFileSync(join(root, "nist/nist.py"), "utf8").replace(/\r\n/g, "\n"));
  pages.set("404.html", shell("Not found", "This page does not exist.", "/", `<h1>There is no page here</h1><p><a href="/">See the newest results</a></p>`));
  // One page until 24 December 2026, now a column of the other.
  pages.set("_redirects", "/1.9.2/rosalind-javascript/* /1.9.2/rosalind/ 301\n");
  pages.set("robots.txt", "User-agent: *\nAllow: /\n");
  return pages;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2), drafts = args.includes("--drafts");
  const out = resolve(args.find((a) => a !== "--drafts") || join(here, "dist"));
  rmSync(join(here, "dist"), { recursive: true, force: true });
  for (const [path, text] of build({ drafts })) {
    mkdirSync(dirname(join(out, path)), { recursive: true });
    writeFileSync(join(out, path), text);
  }
  for (const [version, integrity] of Object.entries(PACKAGES)) await unpack(version, integrity, join(out, "packages", `biolang-${version}`));
  for (const own of ["site.css", "site.js", "favicon.svg", "design", "run"]) cpSync(join(here, own), join(out, own), { recursive: true });
  console.log(`built ${out}`);
}
