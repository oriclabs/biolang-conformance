// Runs the JavaScript programs of nist/code/ in a browser, unchanged: the page
// maps "biolang" to the npm package's browser build, and the package fetches
// the CSV files from this server. Prints {dataset: {output, error}} as JSON.
//
//   node browser.mjs <folder of programs> <folder with node_modules> <datasets...>
import http from "node:http";
import { readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { extname, join, normalize } from "node:path";

const [code, packages, ...names] = process.argv.slice(2);
const { chromium } = createRequire(join(packages, "package.json"))("playwright");
const TYPES = { ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".wasm": "application/wasm", ".html": "text/html" };
const page = `<!doctype html><meta charset="utf-8"><title>NIST</title>
<script type="importmap">{"imports": {"biolang": "/node_modules/biolang/browser.js"}}</script>
<script type="module">
try { await import("./javascript.mjs"); console.log("PROGRAM ENDED"); } catch (e) { console.log("PROGRAM FAILED " + e.name + ": " + e.message); }
</script>`;
const server = http.createServer(async (request, response) => {
  const path = normalize(decodeURIComponent(new URL(request.url, "http://x").pathname)).replace(/^[\\/]+/, "");
  if (path.includes("..")) return response.writeHead(403).end();
  if (/[\\/]$/.test(path)) return response.writeHead(200, { "content-type": "text/html" }).end(page);
  try {
    const body = await readFile(path.startsWith("node_modules") ? join(packages, path) : join(code, path));
    response.writeHead(200, { "content-type": TYPES[extname(path)] ?? "text/plain" }).end(body);
  } catch {
    response.writeHead(404).end();
  }
}).listen(0, "127.0.0.1");
await new Promise((ready) => server.once("listening", ready));

const browser = await chromium.launch();
const results = {};
const waiting = [...names];
const worker = async () => {
  for (let name; (name = waiting.shift());) {
    const tab = await browser.newPage();
    const lines = [];
    results[name] = await new Promise((done) => {
      const end = (error) => done({ output: lines.join("\n"), error });
      tab.on("console", (message) => {
        const text = message.text();
        if (text === "PROGRAM ENDED") end("");
        else if (text.startsWith("PROGRAM FAILED ")) end(text.slice(15));
        else if (message.type() === "log") lines.push(text);
      });
      tab.on("pageerror", (e) => end(`${e.name}: ${e.message}`));
      setTimeout(() => end("no answer in 60 seconds"), 60000).unref();
      tab.goto(`http://127.0.0.1:${server.address().port}/${name}/`).catch((e) => end(e.message));
    });
    await tab.close();
  }
};
await Promise.all(Array.from({ length: 3 }, worker));
console.log(JSON.stringify({ browser: `Chromium ${browser.version()}`, results }));
await browser.close();
server.close();
