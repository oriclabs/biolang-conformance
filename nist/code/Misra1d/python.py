# NIST's Misra1d: nonlinear regression. Misra1d.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Misra1d.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0]*b[1]*x * ((1 + b[1]*x)**(-1))")

for start in [[450.0, 0.0003], [500.0, 0.0001]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
