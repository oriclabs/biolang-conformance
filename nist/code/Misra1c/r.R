# NIST's Misra1c: nonlinear regression. Misra1c.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Misra1c.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] * (1 - (1 + 2*b[1]*x)**(-0.5))")

for (start in list(c(600.0, 0.0002), c(500.0, 0.0001))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
