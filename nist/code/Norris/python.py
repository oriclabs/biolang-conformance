# NIST's Norris: linear regression. Norris.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("Norris.csv")
fit = bl.lm(bl.col(data, "x"), bl.col(data, "y"))

print("coefficients", [fit["intercept"], fit["slope"]])
print("standard error of the slope", fit["std_error"])
print("R squared", fit["r_squared"])
