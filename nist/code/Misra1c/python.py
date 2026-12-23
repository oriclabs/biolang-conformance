# NIST's Misra1c: nonlinear regression. Misra1c.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Misra1c.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0] * (1 - (1 + 2*b[1]*x)**(-0.5))")

for start in [[600.0, 0.0002], [500.0, 0.0001]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
