# NIST's Pontius: linear regression. Pontius.csv has NIST's numbers.
# Its columns x2 and on are the powers of x.
import biolang as bl

data = bl.read_csv("Pontius.csv")
fit = bl.lm("y ~ x + x2", data)

print("coefficients", fit["coefficients"])
print("standard errors", fit["std_errors"])
print("R squared", fit["r_squared"])
print("F statistic", fit["f_statistic"])
