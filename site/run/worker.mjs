// Runs one of a dataset's programs for the Run button. The page starts it from the
// dataset's own folder (run.mjs there imports this), so the program finds its CSV file.
const show = (...values) => postMessage({ text: values.map(String).join(" ") });
console.log = show;
self.onmessage = async ({ data: { lang, base } }) => {
  try {
    if (lang === "javascript") await import(new URL("javascript.run.mjs", base));
    else {
      const [{ BioLang }, program] = await Promise.all([import(self.biolangPackage), fetch(new URL("biolang.bl", base)).then((r) => r.text())]);
      const bl = await BioLang.create();
      const { output, error } = bl.run(program);
      if (output) show(output.trimEnd());
      if (error) throw new Error(error);
    }
    postMessage({ done: true });
  } catch (e) {
    postMessage({ done: true, error: `${e.name}: ${e.message}` });
  }
};
