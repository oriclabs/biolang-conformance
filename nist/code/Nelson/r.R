# NIST's Nelson: nonlinear regression. Nelson.csv has NIST's numbers.
# NIST fits the logarithm of y, the column log_y.
library(biolang)

data <- bl$read_csv("Nelson.csv")
x <- Map(c, data$x1, data$x2)
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] - b[1]*x[0] * exp(-b[2]*x[1])")

for (start in list(c(2.5, 5e-09, -0.05), c(2.0, 0.0001, -0.01))) {
  fit <- bl$nls(x, data$log_y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
