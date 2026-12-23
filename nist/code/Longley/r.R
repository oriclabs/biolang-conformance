# NIST's Longley: linear regression. Longley.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Longley.csv")
fit <- bl$lm("y ~ x1 + x2 + x3 + x4 + x5 + x6", data)

cat("coefficients", format(fit$coefficients, digits = 17), "\n")
cat("standard errors", format(fit$std_errors, digits = 17), "\n")
cat("R squared", format(fit$r_squared, digits = 17), "\n")
cat("F statistic", format(fit$f_statistic, digits = 17), "\n")
