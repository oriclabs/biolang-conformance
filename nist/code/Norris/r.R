# NIST's Norris: linear regression. Norris.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Norris.csv")
fit <- bl$lm(data$x, data$y)

cat("coefficients", format(c(fit$intercept, fit$slope), digits = 17), "\n")
cat("standard error of the slope", format(fit$std_error, digits = 17), "\n")
cat("R squared", format(fit$r_squared, digits = 17), "\n")
