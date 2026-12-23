# NIST's MGH09: nonlinear regression. MGH09.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("MGH09.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0] * (x**2 + x*b[1]) / (x**2 + x*b[2] + b[3])")

for start in [[0.25, 0.39, 0.415, 0.39], [25.0, 39.0, 41.5, 39.0]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
