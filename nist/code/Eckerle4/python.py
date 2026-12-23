# NIST's Eckerle4: nonlinear regression. Eckerle4.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Eckerle4.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| (b[0]/b[1]) * exp(-0.5 * ((x - b[2])/b[1])**2)")

for start in [[1.5, 5.0, 450.0], [1.0, 10.0, 500.0]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
