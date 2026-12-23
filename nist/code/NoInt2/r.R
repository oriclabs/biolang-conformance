# NIST's NoInt2: linear regression. NoInt2.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("NoInt2.csv")
fit <- bl$lm("y ~ x - 1", data)

cat("coefficients", format(as.numeric(fit$coefficients), digits = 17), "\n")
cat("standard errors", format(as.numeric(fit$std_errors), digits = 17), "\n")
cat("R squared", format(fit$r_squared, digits = 17), "\n")
