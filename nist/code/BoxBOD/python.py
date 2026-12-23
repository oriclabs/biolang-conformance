# NIST's BoxBOD: nonlinear regression. BoxBOD.csv has NIST's numbers.
# From the second start nls stops with an error: it finds no answer there.
import biolang as bl

data = bl.read_csv("BoxBOD.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0] * (1 - exp(-b[1]*x))")

for start in [[100.0, 0.75], [1.0, 1.0]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
