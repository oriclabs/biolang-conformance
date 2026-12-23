# NIST's DanWood: nonlinear regression. DanWood.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("DanWood.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] * x**b[1]")

for (start in list(c(0.7, 4.0), c(1.0, 5.0))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
