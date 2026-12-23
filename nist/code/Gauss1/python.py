# NIST's Gauss1: nonlinear regression. Gauss1.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Gauss1.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0]*exp(-b[1]*x) + b[2]*exp(-(x - b[3])**2 / b[4]**2) + b[5]*exp(-(x - b[6])**2 / b[7]**2)")

for start in [[94.0, 0.0105, 99.0, 63.0, 25.0, 71.0, 180.0, 20.0], [97.0, 0.009, 100.0, 65.0, 20.0, 70.0, 178.0, 16.5]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
