// Presses every Run button of a built site in Chromium and compares what the
// programs print with the recorded results.
//
//   node site/run-test.mjs <built site> <folder with node_modules/playwright>
import assert from "node:assert/strict";
import { createReadStream, existsSync, readFileSync, statSync } from "node:fs";
import http from "node:http";
import { createRequire } from "node:module";
import { dirname, extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";

const [site, packages] = process.argv.slice(2);
const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const { chromium } = createRequire(join(packages, "package.json"))("playwright");
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".wasm": "application/wasm", ".json": "application/json" };
const server = http.createServer((request, response) => {
  let path = join(site, normalize(decodeURIComponent(new URL(request.url, "http://x").pathname)));
  if (path.endsWith("\\") || path.endsWith("/")) path = join(path, "index.html");
  if (!existsSync(path) || !statSync(path).isFile()) return response.writeHead(404).end();
  response.writeHead(200, { "content-type": TYPES[extname(path)] ?? "text/plain" });
  createReadStream(path).pipe(response);
}).listen(0, "127.0.0.1");
await new Promise((ready) => server.once("listening", ready));

// The answers of an output. Browsers may differ in the last digits of Math.exp, so a fit without
// error leaves other rounding (below 1e-8), and one that is refused gives up at another place.
const refused = (text) => text.split("\n").filter((line) => /^\w*Error: /.test(line)).map((line) => line.replace(/^\w+: |\(.*/g, ""));
const numbers = (text) => (text.replace(/^\w*Error: .*$/gm, "").match(/-?\d+(?:\.\d+)?(?:e[-+]?\d+)?/g) ?? []).map(Number);
const close = (a, b) => Math.abs(a - b) <= Math.max(1e-8, 1e-6 * Math.abs(b));
const browser = await chromium.launch();
const wrong = [];
let ran = 0;
for (const version of Object.keys(JSON.parse(readFileSync(join(root, "site/packages.json"), "utf8")))) {
  const { printed } = JSON.parse(readFileSync(join(root, `results/${version}/nist-sdks-linux-x86_64.json`), "utf8"));
  const waiting = Object.keys(printed.browser).flatMap((name) => ["javascript", "biolang"].map((lang) => [name, lang]));
  const context = await browser.newContext();
  await Promise.all(Array.from({ length: 4 }, async () => {
    const page = await context.newPage();
    for (let next; (next = waiting.shift());) {
      const [name, lang] = next;
      await page.goto("about:blank");
      await page.goto(`http://127.0.0.1:${server.address().port}/${version}/nist/${name.toLowerCase()}/#${lang}`);
      const box = page.locator(`.run[data-lang=${lang}]`);
      await page.locator(`#${lang} .go`).click();
      await box.locator("[role=status]", { hasText: /seconds|could not/ }).waitFor({ timeout: 60000 });
      const got = (await box.locator("code").textContent()).trim(), want = printed[lang === "javascript" ? "browser" : lang][name].trim();
      const a = numbers(got), b = numbers(want);
      ran += 1;
      if (!a.length || a.length !== b.length || !a.every((x, i) => close(x, b[i])) || String(refused(got)) !== String(refused(want))) wrong.push(`${name} ${lang}:\n${got}\n--- recorded\n${want}`);
    }
  }));
  await context.close();
}
await browser.close();
server.close();
assert.deepEqual(wrong, []);
console.log(`${ran} programs ran from their Run buttons and print what is recorded`);
