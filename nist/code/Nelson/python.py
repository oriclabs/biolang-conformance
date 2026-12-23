# NIST's Nelson: nonlinear regression. Nelson.csv has NIST's numbers.
# NIST fits the logarithm of y, the column log_y.
import biolang as bl

data = bl.read_csv("Nelson.csv")
x = list(zip(bl.col(data, "x1"), bl.col(data, "x2")))
# The model is written in BioLang: the engine calls it for every point.
model = bl.eval("|x, b| b[0] - b[1]*x[0] * exp(-b[2]*x[1])")

for start in [[2.5, 5e-09, -0.05], [2.0, 0.0001, -0.01]]:
    fit = bl.nls(x, bl.col(data, "log_y"), model, start)
    print("parameters", fit["params"])
    print("standard errors", fit["std_errors"])
    print("residual sum of squares", fit["rss"])
