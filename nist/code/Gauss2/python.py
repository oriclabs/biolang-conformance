# NIST's Gauss2: nonlinear regression. Gauss2.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Gauss2.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0]*exp(-b[1]*x) + b[2]*exp(-(x - b[3])**2 / b[4]**2) + b[5]*exp(-(x - b[6])**2 / b[7]**2)")

for start in [[98.0, 0.0105, 103.0, 105.0, 20.0, 73.0, 150.0, 20.0], [96.0, 0.009, 103.0, 106.0, 18.0, 72.0, 151.0, 18.0]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
