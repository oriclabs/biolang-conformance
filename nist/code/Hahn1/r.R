# NIST's Hahn1: nonlinear regression. Hahn1.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Hahn1.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| (b[0] + b[1]*x + b[2]*x**2 + b[3]*x**3) / (1 + b[4]*x + b[5]*x**2 + b[6]*x**3)")

for (start in list(c(1.0, -0.1, 0.005, -1e-06, -0.005, 0.0001, -1e-07), c(10.0, -1.0, 0.05, -1e-05, -0.05, 0.001, -1e-06))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
