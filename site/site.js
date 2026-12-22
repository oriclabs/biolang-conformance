// The light and dark button. The page works without it.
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
