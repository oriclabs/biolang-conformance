# NIST's Rat42: nonlinear regression. Rat42.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Rat42.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] / (1 + exp(b[1] - b[2]*x))")

for (start in list(c(75.0, 2.5, 0.07), c(100.0, 1.0, 0.1))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
