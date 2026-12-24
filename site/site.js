// The light and dark button, and the search over long lists. The pages work without them.
const button = document.getElementById("theme");
const show = () => {
  const dark = document.documentElement.dataset.theme === "dark";
  button.textContent = dark ? "Light" : "Dark";
  button.setAttribute("aria-label", dark ? "Use the light colours" : "Use the dark colours");
};
button.hidden = false;
show();
button.addEventListener("click", () => BioLangTheme.toggle());
document.addEventListener("biolang:theme", show);

// Programs in several languages become tabs. The language chosen stays for the next page.
const remembered = { get() { try { return localStorage.getItem("language"); } catch { return null; } }, set(v) { try { localStorage.setItem("language", v); } catch { /* private window */ } } };
const choose = new Map();
for (const box of document.querySelectorAll(".programs")) {
  const panels = [...box.children];
  if (panels.length < 2) { panels[0].open = true; continue; }
  const list = document.createElement("div");
  list.className = "tabs";
  list.setAttribute("role", "tablist");
  list.setAttribute("aria-label", box.dataset.label);
  const tabs = panels.map((panel) => {
    const tab = document.createElement("button");
    tab.type = "button";
    tab.id = `tab-${panel.id}`;
    tab.textContent = panel.firstElementChild.textContent;
    tab.setAttribute("role", "tab");
    tab.setAttribute("aria-controls", panel.id);
    const body = document.createElement("div");
    body.append(...[...panel.childNodes].slice(1));
    body.id = panel.id;
    body.setAttribute("role", "tabpanel");
    body.setAttribute("aria-labelledby", tab.id);
    panel.replaceWith(body);
    list.append(tab);
    return { tab, body };
  });
  const show = (id) => tabs.forEach(({ tab, body }) => {
    const on = body.id === id;
    tab.setAttribute("aria-selected", on);
    tab.tabIndex = on ? 0 : -1;
    body.hidden = !on;
  });
  tabs.forEach(({ tab, body }, i) => {
    tab.addEventListener("click", () => { show(body.id); remembered.set(body.id); });
    tab.addEventListener("keydown", (e) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (!step) return;
      e.preventDefault();
      const next = tabs[(i + step + tabs.length) % tabs.length].tab;
      next.click();
      next.focus();
    });
    choose.set(body.id, show);
  });
  box.prepend(list);
  show(tabs.some(({ body }) => body.id === remembered.get()) ? remembered.get() : tabs[0].body.id);
}

// A link to a program shows it.
const opened = () => { const id = location.hash.slice(1); if (choose.has(id)) { choose.get(id)(id); document.getElementById(id).parentElement.scrollIntoView(); } };
addEventListener("hashchange", opened);
opened();

// Run and Copy lie over the top right corner of a program, as on biolang.dev.
const small = (text, act) => {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = text;
  button.addEventListener("click", act);
  return button;
};
const corner = (pre) => {
  const box = document.createElement("div"), buttons = document.createElement("div");
  box.className = "code";
  buttons.className = "corner";
  const copy = small("Copy", async () => {
    try { await navigator.clipboard.writeText(pre.textContent); copy.textContent = "Copied"; } catch { copy.textContent = "Not copied"; }
    setTimeout(() => { copy.textContent = "Copy"; }, 1500);
  });
  pre.replaceWith(box);
  buttons.append(copy);
  box.append(buttons, pre);
  return box;
};
const programs = new Map([...document.querySelectorAll(".programs pre:first-of-type")].map((pre) => [pre.parentElement, corner(pre)]));

// The JavaScript and BioLang programs run here, in a worker, with the release's npm package.
// What they print opens under the program.
for (const hint of document.querySelectorAll(".run")) {
  const { lang, version } = hint.dataset;
  hint.innerHTML = `<span class="dim">Runs in your browser with BioLang ${version}, a download of about 5 MB the first time.</span>`;
  hint.hidden = false;
  const program = programs.get(hint.parentElement);
  const output = document.createElement("section");
  output.className = "output";
  output.hidden = true;
  output.setAttribute("aria-label", "Output");
  output.innerHTML = '<div class="bar"><span>Output</span><span role="status"></span></div><pre tabindex="0"><code></code></pre>';
  const says = output.querySelector("[role=status]"), printed = output.querySelector("code");
  const close = small("\u00d7", () => { output.hidden = true; program.classList.remove("ran"); run.focus(); });
  close.setAttribute("aria-label", "Close the output");
  says.after(close);
  corner(printed.parentElement);
  program.append(output);
  let worker = null;
  const end = (text) => { worker.terminate(); worker = null; run.textContent = "\u25b6 Run"; says.textContent = text; close.hidden = false; };
  const run = small("\u25b6 Run", () => {
    if (worker) return end("Stopped");
    const began = performance.now(), lines = [];
    run.textContent = "Stop";
    says.textContent = "Running";
    printed.textContent = "";
    close.hidden = true;
    hint.hidden = true;
    output.hidden = false;
    program.classList.add("ran");
    worker = new Worker(new URL("run.mjs", location.href), { type: "module" });
    worker.onerror = () => { end("Failed"); printed.textContent = "BioLang could not be loaded. Check the connection and try again."; };
    worker.onmessage = ({ data }) => {
      if (data.text !== undefined) lines.push(data.text);
      if (data.error) lines.push(data.error);
      printed.textContent = lines.join("\n");
      if (data.done) end(`${data.error ? "Stopped with an error, " : ""}${((performance.now() - began) / 1000).toFixed(3)} s`);
    };
    worker.postMessage({ lang, base: new URL(".", location.href).href });
  });
  run.className = "go";
  program.querySelector(".corner").prepend(run);
}

for (const find of document.querySelectorAll(".find")) {
  const rows = [...document.getElementById(find.dataset.for).tBodies[0].rows];
  if (rows.length < 20) continue;
  const fails = rows.some((row) => "fail" in row.dataset);
  find.innerHTML = `<input type="search" aria-label="Search the cases" placeholder="Search" autocomplete="off" spellcheck="false">${fails ? '<label><input type="checkbox"> Only failures</label>' : ""}<span class="dim" role="status"></span>`;
  find.hidden = false;
  const [text, only] = find.querySelectorAll("input");
  const filter = () => {
    const words = text.value.toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const row of rows) {
      const inside = row.textContent.toLowerCase();
      row.hidden = !words.every((word) => inside.includes(word)) || Boolean(only?.checked && !("fail" in row.dataset));
      shown += !row.hidden;
    }
    find.querySelector("[role=status]").textContent = shown === rows.length ? `${rows.length} cases` : `${shown} of ${rows.length} cases`;
  };
  find.addEventListener("input", filter);
  filter();
}
