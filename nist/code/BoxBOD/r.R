# NIST's BoxBOD: nonlinear regression. BoxBOD.csv has NIST's numbers.
# From the second start nls stops with an error: it finds no answer there.
library(biolang)

data <- bl$read_csv("BoxBOD.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] * (1 - exp(-b[1]*x))")

for (start in list(c(100.0, 0.75), c(1.0, 1.0))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
