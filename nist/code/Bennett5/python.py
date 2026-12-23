# NIST's Bennett5: nonlinear regression. Bennett5.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Bennett5.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0] * (b[1] + x)**(-1/b[2])")

for start in [[-1500.0, 45.0, 0.85], [-2000.0, 50.0, 0.8]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
