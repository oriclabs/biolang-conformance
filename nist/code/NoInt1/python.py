# NIST's NoInt1: linear regression. NoInt1.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("NoInt1.csv")
fit = bl.lm("y ~ x - 1", data)

print("coefficients", fit["coefficients"])
print("standard errors", fit["std_errors"])
print("R squared", fit["r_squared"])
