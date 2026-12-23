# NIST's Misra1a: nonlinear regression. Misra1a.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Misra1a.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] * (1 - exp(-b[1]*x))")

for (start in list(c(250.0, 0.0005), c(500.0, 0.0001))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
