# NIST's Misra1d: nonlinear regression. Misra1d.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Misra1d.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0]*b[1]*x * ((1 + b[1]*x)**(-1))")

for (start in list(c(450.0, 0.0003), c(500.0, 0.0001))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
