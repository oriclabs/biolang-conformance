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

// A link to a program opens it.
const opened = () => { const at = document.getElementById(location.hash.slice(1)); if (at?.tagName === "DETAILS") { at.open = true; at.scrollIntoView(); } };
addEventListener("hashchange", opened);
opened();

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
