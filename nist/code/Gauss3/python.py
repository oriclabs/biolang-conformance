# NIST's Gauss3: nonlinear regression. Gauss3.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Gauss3.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0]*exp(-b[1]*x) + b[2]*exp(-(x - b[3])**2 / b[4]**2) + b[5]*exp(-(x - b[6])**2 / b[7]**2)")

for start in [[96.0, 0.0096, 80.0, 110.0, 25.0, 74.0, 139.0, 25.0], [94.9, 0.009, 90.1, 113.0, 20.0, 73.8, 140.0, 20.0]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
