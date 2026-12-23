# NIST's Chwirut1: nonlinear regression. Chwirut1.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Chwirut1.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| exp(-b[0]*x) / (b[1] + b[2]*x)")

for start in [[0.15, 0.008, 0.01], [0.1, 0.01, 0.02]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
