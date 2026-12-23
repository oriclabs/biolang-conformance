# NIST's PiDigits: summary statistics. PiDigits.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("PiDigits.csv")
y = bl.col(data, "y")
m = bl.mean(y)
d = [v - m for v in y]
products = [a * b for a, b in zip(d, d[1:])]

print("mean", m)
print("standard deviation", bl.stdev(y))
print("autocorrelation", bl.sum(products) / bl.sum([v * v for v in d]))
