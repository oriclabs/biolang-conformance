# NIST's Longley: linear regression. Longley.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Longley.csv")
fit = bl.lm("y ~ x1 + x2 + x3 + x4 + x5 + x6", data)

print("coefficients", fit["coefficients"])
print("standard errors", fit["std_errors"])
print("R squared", fit["r_squared"])
print("F statistic", fit["f_statistic"])
