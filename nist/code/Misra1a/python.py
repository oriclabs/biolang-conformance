# NIST's Misra1a: nonlinear regression. Misra1a.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Misra1a.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0] * (1 - exp(-b[1]*x))")

for start in [[250.0, 0.0005], [500.0, 0.0001]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
