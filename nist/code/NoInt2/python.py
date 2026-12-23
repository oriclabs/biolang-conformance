# NIST's NoInt2: linear regression. NoInt2.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("NoInt2.csv")
fit = bl.lm("y ~ x - 1", data)

print("coefficients", fit["coefficients"])
print("standard errors", fit["std_errors"])
print("R squared", fit["r_squared"])
