# NIST's Filip: linear regression. Filip.csv has NIST's numbers.
# Its columns x2 and on are the powers of x.
library(biolang)

data <- bl$read_csv("Filip.csv")
fit <- bl$lm("y ~ x + x2 + x3 + x4 + x5 + x6 + x7 + x8 + x9 + x10", data)

cat("coefficients", format(fit$coefficients, digits = 17), "\n")
cat("standard errors", format(fit$std_errors, digits = 17), "\n")
cat("R squared", format(fit$r_squared, digits = 17), "\n")
cat("F statistic", format(fit$f_statistic, digits = 17), "\n")
