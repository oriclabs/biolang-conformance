# NIST's Kirby2: nonlinear regression. Kirby2.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Kirby2.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| (b[0] + b[1]*x + b[2]*x**2) / (1 + b[3]*x + b[4]*x**2)")

for (start in list(c(1.5, -0.15, 0.0025, -0.0015, 2e-05), c(2.0, -0.1, 0.003, -0.001, 1e-05))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
