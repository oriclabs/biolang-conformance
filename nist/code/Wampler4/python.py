# NIST's Wampler4: linear regression. Wampler4.csv has NIST's numbers.
# Its columns x2 and on are the powers of x.
import biolang as bl

data = bl.read_csv("Wampler4.csv")
fit = bl.lm("y ~ x + x2 + x3 + x4 + x5", data)

print("coefficients", fit["coefficients"])
print("standard errors", fit["std_errors"])
print("R squared", fit["r_squared"])
print("F statistic", fit["f_statistic"])
