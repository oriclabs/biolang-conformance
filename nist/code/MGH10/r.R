# NIST's MGH10: nonlinear regression. MGH10.csv has NIST's numbers.
# From the second start nls stops with an error: it finds no answer there.
library(biolang)

data <- bl$read_csv("MGH10.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] * exp(b[1] / (x + b[2]))")

for (start in list(c(0.02, 4000.0, 250.0), c(2.0, 400000.0, 25000.0))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
