#!/usr/bin/env python3
"""Writes nist/code/: for each NIST dataset its numbers as a CSV file and one
short program in each language, which prints what NIST certifies.

    python nist/programs.py

The programs are what sdks.py runs and what the site shows.
"""
import math
import re
from pathlib import Path

import nist

HERE = Path(__file__).resolve().parent
LANGS = {"biolang": "bl", "python": "py", "r": "R", "javascript": "mjs", "dotnet": "cs", "go": "go", "dart": "dart", "c": "c"}
NAMES = {"biolang": "BioLang", "python": "Python", "r": "R", "javascript": "JavaScript", "dotnet": ".NET", "go": "Go", "dart": "Dart", "c": "C"}


def dataset(kind, name):
    """The columns NIST gives, the formula or groups, and the starts."""
    lines, _ = nist.Runner(None, str(HERE / "data")).text(kind, name)
    if kind == "univ":
        return {"y": [float(l) for l in lines[60:] if l.strip()]}, None
    if kind == "anova":
        groups = {}
        for l in lines[60:]:
            if l.strip():
                g, v = l.split()[:2]
                groups.setdefault(f"group{int(g)}", []).append(float(v))
        return groups, None
    if kind == "lls":
        rows = [r for r in map(nist.numbers, lines[60:]) if len(r) >= 2]
        power = {"Pontius": 2, "Filip": 10}.get(name, 5 if name.startswith("Wampler") else 1)
        cols = {"y": [r[0] for r in rows]}
        if len(rows[0]) > 2:
            cols.update({f"x{i}": [r[i] for r in rows] for i in range(1, len(rows[0]))})
        else:
            cols.update({"x" if d == 1 else f"x{d}": [r[1] ** d for r in rows] for d in range(1, power + 1)})
        return cols, "y ~ " + " + ".join(list(cols)[1:]) + (" - 1" if name.startswith("NoInt") else "")
    starts = ([], [])
    for l in lines:
        left, _, right = l.strip().partition("=")
        if left.startswith("b") and right and left[1:].strip().isdigit():
            a, b = nist.numbers(right)[:2]
            starts[0].append(a)
            starts[1].append(b)
    at = max(i for i, l in enumerate(lines) if l.startswith("Data:"))
    rows = [r for r in map(nist.numbers, lines[at + 1:]) if len(r) >= 2]
    if name == "Nelson":
        return {"log_y": [math.log(r[0]) for r in rows], "x1": [r[1] for r in rows], "x2": [r[2] for r in rows]}, starts
    return {"y": [r[0] for r in rows], "x": [r[1] for r in rows]}, starts


def about(kind, name, cols):
    what = {"univ": "summary statistics", "anova": "one-way analysis of variance", "lls": "linear regression", "nls": "nonlinear regression"}[kind]
    text = [f"NIST's {name}: {what}. {name}.csv has NIST's numbers."]
    if kind == "lls" and "x2" in cols and "x" in cols:
        text.append("Its columns x2 and on are the powers of x.")
    if name == "Nelson":
        text.append("NIST fits the logarithm of y, the column log_y.")
    if name in nist.REFUSED:
        text.append("From the second start nls stops with an error: it finds no answer there.")
    return text


def numbers(values):
    return ", ".join(repr(v) for v in values)


def js_model(model):
    model = re.sub(r"-(\(x - b\[\d\]\)\*\*2)", r"-(\1)", model)  # JavaScript wants the brackets
    return re.sub(r"\b(exp|cos|sin|atan)\(", r"Math.\1(", model).replace(nist.PI, "Math.PI")


def program(lang, kind, name, cols, more):
    file, y = f"{name}.csv", "log_y" if name == "Nelson" else "y"
    note = about(kind, name, cols)
    comment = "\n".join(("# " if lang in ("biolang", "r", "python") else "// ") + n for n in note)
    if lang == "c":
        comment = "/* " + "\n * ".join(note) + " */"
    groups, form = list(cols), {"univ": "univ", "anova": "anova", "nls": "nls"}.get(kind) or ("line" if name == "Norris" else "lm")
    if kind == "nls":
        model, (far, near) = nist.MODELS[name], more
    pair = name == "Nelson"
    f_too = form == "lm" and not name.startswith(("NoInt", "Wampler1", "Wampler2"))

    if lang == "biolang":
        out = [comment, f'let data = read_csv("{file}")']
        if form == "univ":
            out += ["let y = data.y", "let m = mean(y)", "let d = y |> map(|v| v - m)", "let products = range(1, len(d)) |> map(|i| d[i] * d[i - 1])",
                    "", 'println(f"mean {m}")', 'println(f"standard deviation {stdev(y)}")', 'println(f"autocorrelation {sum(products) / sum(d |> map(|v| v * v))}")']
        elif form == "anova":
            out += [f"let result = anova([{', '.join('data.' + g for g in groups)}])", ""]
            out += [f'println(f"{t} {{result.{k}}}")' for t, k in ANOVA]
        elif form == "line":
            out += ["let fit = lm(data.x, data.y)", "", 'println(f"coefficients [{fit.intercept}, {fit.slope}]")', 'println(f"standard error of the slope {fit.std_error}")', 'println(f"R squared {fit.r_squared}")']
        elif form == "lm":
            out += [f'let fit = lm("{more}", data)', ""] + [f'println(f"{t} {{fit.{k}}}")' for t, k in LM[:4 if f_too else 3]]
        else:
            out += [f"let x = range(0, len(data)) |> map(|i| [data.x1[i], data.x2[i]])" if pair else "let x = data.x", f"let model = |x, b| {model}", "",
                    f"for start in [[{numbers(near)}], [{numbers(far)}]] {{", f"  let fit = nls(x, data.{y}, model, start)"] + [f'  println(f"{t} {{fit.{k}}}")' for t, k in NLS] + ["}"]
    elif lang == "python":
        out = [comment, "import biolang as bl", "", f'data = bl.read_csv("{file}")']
        if form == "univ":
            out += ['y = bl.col(data, "y")', "m = bl.mean(y)", "d = [v - m for v in y]", "products = [a * b for a, b in zip(d, d[1:])]", "",
                    'print("mean", m)', 'print("standard deviation", bl.stdev(y))', 'print("autocorrelation", bl.sum(products) / bl.sum([v * v for v in d]))']
        elif form == "anova":
            out += [f"result = bl.anova([bl.col(data, g) for g in {[*groups]!r}])".replace("'", '"'), ""] + [f'print("{t}", result["{k}"])' for t, k in ANOVA]
        elif form == "line":
            out += ['fit = bl.lm(bl.col(data, "x"), bl.col(data, "y"))', "", 'print("coefficients", [fit["intercept"], fit["slope"]])', 'print("standard error of the slope", fit["std_error"])', 'print("R squared", fit["r_squared"])']
        elif form == "lm":
            out += [f'fit = bl.lm("{more}", data)', ""] + [f'print("{t}", fit["{k}"])' for t, k in LM[:4 if f_too else 3]]
        else:
            out += ['x = list(zip(bl.col(data, "x1"), bl.col(data, "x2")))' if pair else 'x = bl.col(data, "x")', "# The model is written in BioLang: the engine calls it for every point.",
                    f'model = bl.eval("|x, b| {model}")', "", f"for start in [[{numbers(near)}], [{numbers(far)}]]:", f'    fit = bl.nls(x, bl.col(data, "{y}"), model, start)'] + [f'    print("{t}", fit["{k}"])' for t, k in NLS]
    elif lang == "r":
        show = lambda t, e, pad="": f'{pad}cat("{t}", format({e}, digits = 17), "\\n")'
        out = [comment, "library(biolang)", "", f'data <- bl$read_csv("{file}")']
        if form == "univ":
            out += ["y <- data$y", "m <- bl$mean(y)", "d <- y - m", "products <- d[-1] * d[-length(d)]", "", show("mean", "m"), show("standard deviation", "bl$stdev(y)"), show("autocorrelation", "bl$sum(products) / bl$sum(d^2)")]
        elif form == "anova":
            out += ["result <- bl$anova(unname(as.list(data)))", ""] + [show(t, f"result${k}") for t, k in ANOVA]
        elif form == "line":
            out += ["fit <- bl$lm(data$x, data$y)", "", show("coefficients", "c(fit$intercept, fit$slope)"), show("standard error of the slope", "fit$std_error"), show("R squared", "fit$r_squared")]
        elif form == "lm":
            out += [f'fit <- bl$lm("{more}", data)', ""] + [show(t, f"as.numeric(fit${k})" if name.startswith("NoInt") and k in LISTS else f"fit${k}") for t, k in LM[:4 if f_too else 3]]
        else:
            out += ["x <- Map(c, data$x1, data$x2)" if pair else "x <- data$x", "# The model is written in BioLang: the engine calls it for every point.",
                    f'model <- bl_eval("|x, b| {model}")', "", f"for (start in list(c({numbers(near)}), c({numbers(far)}))) {{", f"  fit <- bl$nls(x, data${y}, model, start)"] + [show(t, f"fit${k}", "  ") for t, k in NLS] + ["}"]
    elif lang == "javascript":
        out = [comment, 'import { BioLang } from "biolang";', "", "const bl = await BioLang.create();", f'const data = bl.readCsv("{file}");']
        if form == "univ":
            out += ['const y = bl.col(data, "y");', "const m = bl.mean(y);", "const d = [...y].map((v) => v - m);", "const products = d.slice(1).map((v, i) => v * d[i]);", "",
                    'console.log("mean", m);', 'console.log("standard deviation", bl.stdev(y));', 'console.log("autocorrelation", bl.sum(products) / bl.sum(d.map((v) => v * v)));']
        elif form == "anova":
            out += [f"const groups = {[*groups]!r};".replace("'", '"'), "const result = bl.anova(groups.map((g) => bl.col(data, g)));", ""] + [f'console.log("{t}", result.{k});' for t, k in ANOVA]
        elif form == "line":
            out += ['const fit = bl.lm(bl.col(data, "x"), bl.col(data, "y"));', "", 'console.log("coefficients", fit.intercept, fit.slope);', 'console.log("standard error of the slope", fit.std_error);', 'console.log("R squared", fit.r_squared);']
        elif form == "lm":
            out += [f'const fit = bl.lm("{more}", data);', ""] + [f'console.log("{t}", {"..." if k in LISTS else ""}fit.{k});' for t, k in LM[:4 if f_too else 3]]
        else:
            out += ['const x2 = bl.col(data, "x2");', 'const x = [...bl.col(data, "x1")].map((v, i) => [v, x2[i]]);'] if pair else ['const x = bl.col(data, "x");']
            out += [f"const model = (x, b) => {js_model(model)};", "", f"for (const start of [[{numbers(near)}], [{numbers(far)}]]) {{", f'  const fit = bl.nls(x, bl.col(data, "{y}"), model, start);'] + [f'  console.log("{t}", {"..." if k in LISTS else ""}fit.{k});' for t, k in NLS] + ["}"]
    elif lang == "dotnet":
        show = lambda t, e, pad="": f'{pad}Console.WriteLine($"{t} {{{e}}}");'
        json = lambda o, k: f'{o}["{k}"]!.ToJsonString()'
        out = [comment, "using System.Text.Json.Nodes;", "using BioLang;", "", "using var bl = new Session();", f'var data = bl.ReadCsv("{file}");']
        if form == "univ":
            out += ['var y = bl.Col(data, "y")!;', "var m = (double)bl.Mean(y)!;", "var d = y.AsArray().Select(v => (double)v! - m).ToArray();", "var products = d.Skip(1).Zip(d, (a, b) => a * b).ToArray();",
                    "var squares = d.Select(v => v * v).ToArray();", "", show("mean", "m:R"), show("standard deviation", "bl.Stdev(y)"), show("autocorrelation", "(double)bl.Sum(Wire.From(products))! / (double)bl.Sum(Wire.From(squares))!:R")]
        elif form == "anova":
            out += [f"string[] groups = [{', '.join(chr(34) + g + chr(34) for g in groups)}];", "var result = bl.Anova(new JsonArray([.. groups.Select(g => bl.Col(data, g)?.DeepClone())]))!;", ""] + [show(t, json("result", k)) for t, k in ANOVA]
        elif form == "line":
            out += ['var fit = bl.Lm(bl.Col(data, "x"), bl.Col(data, "y"))!;', "", show("coefficients", json("fit", "intercept") + "} {" + json("fit", "slope")), show("standard error of the slope", json("fit", "std_error")), show("R squared", json("fit", "r_squared"))]
        elif form == "lm":
            out += [f'var fit = bl.Lm("{more}", data)!;', ""] + [show(t, json("fit", k)) for t, k in LM[:4 if f_too else 3]]
        else:
            out += ['var x1 = bl.Col(data, "x1")!.AsArray();', 'var x2 = bl.Col(data, "x2")!.AsArray();', "var x = new JsonArray([.. x1.Select((v, i) => new JsonArray((double)v!, (double)x2[i]!))]);"] if pair else ['var x = bl.Col(data, "x");']
            out += ["// The model is written in BioLang: the engine calls it for every point.", f'var model = bl.Eval("|x, b| {model}").ValueOrThrow();', "", f"double[][] starts = [[{numbers(near)}], [{numbers(far)}]];", "foreach (var start in starts)", "{",
                    f'    var fit = bl.Nls(x, bl.Col(data, "{y}"), model, Wire.From(start));'] + [show(t, json("fit", k), "    ") for t, k in NLS] + ["}"]
    elif lang == "go":
        body = [f'data := must(bl.ReadCsv("{file}"))']
        extra = []
        if form == "univ":
            body += ['y := must(bl.Col(data, "y"))', "m := must(bl.Mean(y))", "var products, squares []float64", "for i, v := range y {", "\td := v.(float64) - m", "\tsquares = append(squares, d*d)", "\tif i > 0 {",
                     "\t\tproducts = append(products, d*(y[i-1].(float64)-m))", "\t}", "}", "above := must(bl.Sum(products)).(float64)", "below := must(bl.Sum(squares)).(float64)", "", 'fmt.Println("mean", m)', 'fmt.Println("standard deviation", must(bl.Stdev(y)))', 'fmt.Println("autocorrelation", above/below)']
        elif form == "anova":
            body += ["var groups []any", f"for _, g := range []string{{{', '.join(chr(34) + g + chr(34) for g in groups)}}} {{", "\tgroups = append(groups, must(bl.Col(data, g)))", "}", "result := must(bl.Anova(groups))", ""] + [f'fmt.Println("{t}", result["{k}"])' for t, k in ANOVA]
        elif form == "line":
            body += ['fit := must(bl.Lm(must(bl.Col(data, "x")), must(bl.Col(data, "y"))))', "", 'fmt.Println("coefficients", fit["intercept"], fit["slope"])', 'fmt.Println("standard error of the slope", fit["std_error"])', 'fmt.Println("R squared", fit["r_squared"])']
        elif form == "lm":
            body += [f'fit := must(bl.Lm("{more}", data))', ""] + [f'fmt.Println("{t}", fit["{k}"])' for t, k in LM[:4 if f_too else 3]]
        else:
            body += ['x1, x2 := must(bl.Col(data, "x1")), must(bl.Col(data, "x2"))', "var x [][]any", "for i := range x1 {", "\tx = append(x, []any{x1[i], x2[i]})", "}"] if pair else ['x := must(bl.Col(data, "x"))']
            body += [f'y := must(bl.Col(data, "{y}"))', "// The model is written in BioLang: the engine calls it for every point.", f'model := must(bl.Eval("|x, b| {model}"))', "", f"for _, start := range [][]float64{{{{{numbers(near)}}}, {{{numbers(far)}}}}} {{", "\tfit := must(bl.Nls(x, y, model, start))"] + [f'\tfmt.Println("{t}", fit["{k}"])' for t, k in NLS] + ["}"]
        out = [comment, "package main", "", "import (", '\t"fmt"', '\t"log"', '\t"os"', "", '\tbiolang "github.com/oriclabs/biolang/sdk/go"', ")", "", "// must gives the value, or stops the program on an error.", "func must[T any](value T, err error) T {", "\tif err != nil {", "\t\tlog.Fatal(err)", "\t}", "\treturn value", "}", "",
               "func main() {", '\tbl := must(must(biolang.Open(os.Getenv("BIOLANG_LIBRARY"))).Session())', "\tdefer bl.Close()"] + [("\t" + l) if l else "" for l in body] + ["}"]
    elif lang == "dart":
        body = ["final bl = BioLang.open().session();", f"final data = bl.readCsv('{file}');"]
        if form == "univ":
            body += ["final y = (bl.col(data, 'y') as List).cast<num>();", "final m = bl.mean(y) as double;", "final d = [for (final v in y) v - m];", "final products = [for (var i = 1; i < d.length; i++) d[i] * d[i - 1]];", "final squares = [for (final v in d) v * v];", "",
                     "print('mean $m');", "print('standard deviation ${bl.stdev(y)}');", "print('autocorrelation ${(bl.sum(products) as num) / (bl.sum(squares) as num)}');"]
        elif form == "anova":
            body += [f"final groups = [{', '.join(chr(39) + g + chr(39) for g in groups)}];", "final result = bl.anova([for (final g in groups) bl.col(data, g)]) as Map;", ""] + [f"print('{t} ${{result['{k}']}}');" for t, k in ANOVA]
        elif form == "line":
            body += ["final fit = bl.lm(bl.col(data, 'x'), bl.col(data, 'y')) as Map;", "", "print('coefficients ${fit['intercept']} ${fit['slope']}');", "print('standard error of the slope ${fit['std_error']}');", "print('R squared ${fit['r_squared']}');"]
        elif form == "lm":
            body += [f"final fit = bl.lm('{more}', data) as Map;", ""] + [f"print('{t} ${{fit['{k}']}}');" for t, k in LM[:4 if f_too else 3]]
        else:
            body += ["final x1 = bl.col(data, 'x1') as List, x2 = bl.col(data, 'x2') as List;", "final x = [for (var i = 0; i < x1.length; i++) [x1[i], x2[i]]];"] if pair else ["final x = bl.col(data, 'x');"]
            body += ["// The model is written in BioLang: the engine calls it for every point.", f"final model = bl.eval('|x, b| {model}');", "", f"for (final start in [[{numbers(near)}], [{numbers(far)}]]) {{", f"  final fit = bl.nls(x, bl.col(data, '{y}'), model, start) as Map;"] + [f"  print('{t} ${{fit['{k}']}}');" for t, k in NLS] + ["}"]
        out = [comment, "import 'package:biolang/biolang.dart';", "", "void main() {"] + [("  " + l) if l else "" for l in body] + ["}"]
    else:
        body = ["uint64_t bl = open_session();", f'Json *data = call(bl, "read_csv", "[\\"{file}\\"]");']
        show = lambda o, pairs, pad="": [f'{pad}printf("{t} %s\\n", to_wire(jget({o}, "{k}")));' for t, k in pairs]
        col = lambda c: f'to_wire(call_on(bl, "col", data, ", \\"{c}\\""))'
        if form == "univ":
            body += [f"char *y = {col('y')};", 'double m = jnum(callf(bl, "mean", "[%s]", y));', "Json *values = json_parse(y);", "Text products = {0}, squares = {0};", "for (size_t i = 0; i < jlen(values); i++) {", "    double d = jnum(jat(values, i)) - m;", '    text_printf(&squares, "%s%.17g", i ? ", " : "", d * d);',
                     '    if (i) text_printf(&products, "%s%.17g", i > 1 ? ", " : "", d * (jnum(jat(values, i - 1)) - m));', "}", 'double above = jnum(callf(bl, "sum", "[[%s]]", products.data));', 'double below = jnum(callf(bl, "sum", "[[%s]]", squares.data));', "",
                     'printf("mean %.17g\\n", m);', 'printf("standard deviation %s\\n", to_wire(callf(bl, "stdev", "[%s]", y)));', 'printf("autocorrelation %.17g\\n", above / below);']
        elif form == "anova":
            body += [f"const char *groups[] = {{{', '.join(chr(34) + g + chr(34) for g in groups)}}};", "Text lists = {0};", f"for (int i = 0; i < {len(groups)}; i++)", '    text_printf(&lists, "%s%s", i ? ", " : "", to_wire(callf(bl, "col", "[%s, \\"%s\\"]", to_wire(data), groups[i])));', 'Json *result = callf(bl, "anova", "[[%s]]", lists.data);', ""] + show("result", ANOVA)
        elif form == "line":
            body += [f'Json *fit = callf(bl, "lm", "[%s, %s]", {col("x")}, {col("y")});', "", 'printf("coefficients %s %s\\n", to_wire(jget(fit, "intercept")), to_wire(jget(fit, "slope")));'] + show("fit", [("standard error of the slope", "std_error"), ("R squared", "r_squared")])
        elif form == "lm":
            body += [f'Json *fit = callf(bl, "lm", "[\\"{more}\\", %s]", to_wire(data));', ""] + show("fit", LM[:4 if f_too else 3])
        else:
            if pair:
                body += [f"Json *x1 = json_parse({col('x1')}), *x2 = json_parse({col('x2')});", "Text pairs = {0};", "for (size_t i = 0; i < jlen(x1); i++)", '    text_printf(&pairs, "%s[%.17g, %.17g]", i ? ", " : "", jnum(jat(x1, i)), jnum(jat(x2, i)));', "Text list = {0};", 'text_printf(&list, "[%s]", pairs.data);', "char *x = list.data;"]
            else:
                body += [f"char *x = {col('x')};"]
            body += [f"char *y = {col(y)};", "/* The model is written in BioLang: the engine calls it for every point. */", f'char *model = to_wire(eval(bl, "|x, b| {model}"));', "", f'const char *starts[] = {{"[{numbers(near)}]", "[{numbers(far)}]"}};', "for (int i = 0; i < 2; i++) {", '    Json *fit = callf(bl, "nls", "[%s, %s, %s, %s]", x, y, model, starts[i]);'] + show("fit", NLS, "    ") + ["    fflush(stdout);", "}"]
        out = [comment, "/* sample.h and json.h are the small helpers of BioLang's C samples. */", "#include <stdio.h>", "", '#include "sample.h"', "", "int main(void) {"] + [("    " + l) if l else "" for l in body] + ["    return 0;", "}"]
    return "\n".join(out) + "\n"


ANOVA = [("degrees of freedom between", "df_between"), ("degrees of freedom within", "df_within"), ("sum of squares between", "ss_between"), ("sum of squares within", "ss_within"), ("F statistic", "f_statistic"), ("R squared", "eta_squared")]
LM = [("coefficients", "coefficients"), ("standard errors", "std_errors"), ("R squared", "r_squared"), ("F statistic", "f_statistic")]
NLS = [("parameters", "params"), ("standard errors", "std_errors"), ("residual sum of squares", "rss")]
LISTS = {"coefficients", "std_errors", "params"}


def main():
    for _, kind, _, names in nist.SUITES:
        for name in names:
            cols, more = dataset(kind, name)
            to = HERE / "code" / name
            to.mkdir(parents=True, exist_ok=True)
            rows = [",".join(cols)] + [",".join(map(repr, r)) for r in zip(*cols.values(), strict=True)]
            (to / f"{name}.csv").write_text("\n".join(rows) + "\n", newline="\n")
            for lang, ext in LANGS.items():
                (to / f"{lang}.{ext}").write_text(program(lang, kind, name, cols, more), encoding="utf-8", newline="\n")
    print("58 datasets,", len(LANGS), "languages")


if __name__ == "__main__":
    main()
