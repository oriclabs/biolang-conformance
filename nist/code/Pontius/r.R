# NIST's Pontius: linear regression. Pontius.csv has NIST's numbers.
# Its columns x2 and on are the powers of x.
library(biolang)

data <- bl$read_csv("Pontius.csv")
fit <- bl$lm("y ~ x + x2", data)

cat("coefficients", format(fit$coefficients, digits = 17), "\n")
cat("standard errors", format(fit$std_errors, digits = 17), "\n")
cat("R squared", format(fit$r_squared, digits = 17), "\n")
cat("F statistic", format(fit$f_statistic, digits = 17), "\n")
