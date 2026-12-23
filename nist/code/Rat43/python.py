# NIST's Rat43: nonlinear regression. Rat43.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Rat43.csv")
x = bl.col(data, "x")
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0] / ((1 + exp(b[1] - b[2]*x))**(1/b[3]))")

for start in [[700.0, 5.0, 0.75, 1.3], [100.0, 10.0, 1.0, 1.0]]:
    fit = bl.nls(x, bl.col(data, "y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
