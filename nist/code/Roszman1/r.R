# NIST's Roszman1: nonlinear regression. Roszman1.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Roszman1.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] - b[1]*x - atan(b[2] / (x - b[3])) / 3.141592653589793")

for (start in list(c(0.2, -5e-06, 1200.0, -150.0), c(0.1, -1e-05, 1000.0, -100.0))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
