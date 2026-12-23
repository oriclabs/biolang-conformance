# NIST's MGH17: nonlinear regression. MGH17.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("MGH17.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0] + b[1]*exp(-x*b[3]) + b[2]*exp(-x*b[4])")

for start in [[0.5, 1.5, -1.0, 0.01, 0.02], [50.0, 150.0, -100.0, 1.0, 2.0]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
