# NIST's MGH10: nonlinear regression. MGH10.csv has NIST's numbers.
# From the second start nls stops with an error: it finds no answer there.
import biolang as bl

data = bl.read_csv("MGH10.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0] * exp(b[1] / (x + b[2]))")

for start in [[0.02, 4000.0, 250.0], [2.0, 400000.0, 25000.0]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
