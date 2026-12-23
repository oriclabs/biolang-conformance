# NIST's NoInt1: linear regression. NoInt1.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("NoInt1.csv")
fit <- bl$lm("y ~ x - 1", data)

cat("coefficients", format(as.numeric(fit$coefficients), digits = 17), "\n")
cat("standard errors", format(as.numeric(fit$std_errors), digits = 17), "\n")
cat("R squared", format(fit$r_squared, digits = 17), "\n")
