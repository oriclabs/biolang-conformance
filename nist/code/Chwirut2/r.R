# NIST's Chwirut2: nonlinear regression. Chwirut2.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Chwirut2.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| exp(-b[0]*x) / (b[1] + b[2]*x)")

for (start in list(c(0.15, 0.008, 0.01), c(0.1, 0.01, 0.02))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
