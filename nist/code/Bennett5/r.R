# NIST's Bennett5: nonlinear regression. Bennett5.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Bennett5.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] * (b[1] + x)**(-1/b[2])")

for (start in list(c(-1500.0, 45.0, 0.85), c(-2000.0, 50.0, 0.8))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
