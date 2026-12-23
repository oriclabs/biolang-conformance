# NIST's Rat43: nonlinear regression. Rat43.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Rat43.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] / ((1 + exp(b[1] - b[2]*x))**(1/b[3]))")

for (start in list(c(700.0, 5.0, 0.75, 1.3), c(100.0, 10.0, 1.0, 1.0))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
