# NIST's Rat42: nonlinear regression. Rat42.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Rat42.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0] / (1 + exp(b[1] - b[2]*x))")

for start in [[75.0, 2.5, 0.07], [100.0, 1.0, 0.1]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
