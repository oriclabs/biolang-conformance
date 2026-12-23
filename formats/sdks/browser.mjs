// Reads each file of jobs.txt with the npm package in Chromium and saves the
// rows as JSON. The page fetches the test files from this server.
//
//   node browser.mjs <folder of the test files>
import http from "node:http";
import { readFileSync, writeFileSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { extname, join, relative, resolve } from "node:path";
import { chromium } from "playwright";

const files = resolve(process.argv[2]), here = process.cwd();
const jobs = readFileSync("jobs.txt", "utf8").trim().split("\n").map((line) => line.split("\t"));
const url = (path) => (path === "-" ? path : "/files/" + relative(files, path).replaceAll("\\", "/").split("/").map(encodeURIComponent).join("/"));
const TYPES = { ".js": "text/javascript", ".mjs": "text/javascript", ".wasm": "application/wasm" };
const page = `<!doctype html><meta charset="utf-8"><title>Files</title>
<script type="importmap">{"imports": {"biolang": "/node_modules/biolang/browser.js"}}</script>
<script type="module">
import { BioLang } from "biolang";
import { rows } from "/rows.mjs";
const bl = await BioLang.create();
bl.run(await (await fetch("/variants.bl")).text());
window.read = (kind, path, reference) => {
  try { return JSON.stringify({ rows: rows(bl, kind, path, reference) }); } catch (e) { return JSON.stringify({ error: e.message }); }
};
</script>`;
const server = http.createServer(async (request, response) => {
  const path = decodeURIComponent(new URL(request.url, "http://x").pathname);
  if (path.includes("..")) return response.writeHead(403).end();
  if (path === "/") return response.writeHead(200, { "content-type": "text/html" }).end(page);
  try {
    const body = await readFile(path.startsWith("/files/") ? join(files, path.slice(7)) : join(here, path));
    response.writeHead(200, { "content-type": TYPES[extname(path)] ?? "application/octet-stream" }).end(body);
  } catch {
    response.writeHead(404).end();
  }
}).listen(0, "127.0.0.1");
await new Promise((ready) => server.once("listening", ready));
const browser = await chromium.launch();
const tab = await browser.newPage();
await tab.goto(`http://127.0.0.1:${server.address().port}/`);
await tab.waitForFunction(() => window.read);
for (const [kind, path, out, reference] of jobs) {
  writeFileSync(out, await tab.evaluate(([k, p, r]) => window.read(k, p, r), [kind, url(path), url(reference)]));
}
await browser.close();
server.close();
