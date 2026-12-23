# NIST's MGH17: nonlinear regression. MGH17.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("MGH17.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] + b[1]*exp(-x*b[3]) + b[2]*exp(-x*b[4])")

for (start in list(c(0.5, 1.5, -1.0, 0.01, 0.02), c(50.0, 150.0, -100.0, 1.0, 2.0))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
