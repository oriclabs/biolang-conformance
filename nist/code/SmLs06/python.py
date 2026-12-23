# NIST's SmLs06: one-way analysis of variance. SmLs06.csv has NIST's numbers.
import biolang as bl

data = bl.read_csv("SmLs06.csv")
result = bl.anova([bl.col(data, g) for g in ["group1", "group2", "group3", "group4", "group5", "group6", "group7", "group8", "group9"]])

print("degrees of freedom between", result["df_between"])
print("degrees of freedom within", result["df_within"])
print("sum of squares between", result["ss_between"])
print("sum of squares within", result["ss_within"])
print("F statistic", result["f_statistic"])
print("R squared", result["eta_squared"])
