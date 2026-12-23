# NIST's MGH09: nonlinear regression. MGH09.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("MGH09.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] * (x**2 + x*b[1]) / (x**2 + x*b[2] + b[3])")

for (start in list(c(0.25, 0.39, 0.415, 0.39), c(25.0, 39.0, 41.5, 39.0))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
