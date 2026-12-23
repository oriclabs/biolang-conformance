# NIST's Thurber: nonlinear regression. Thurber.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Thurber.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| (b[0] + b[1]*x + b[2]*x**2 + b[3]*x**3) / (1 + b[4]*x + b[5]*x**2 + b[6]*x**3)")

for (start in list(c(1300.0, 1500.0, 500.0, 75.0, 1.0, 0.4, 0.05), c(1000.0, 1000.0, 400.0, 40.0, 0.7, 0.3, 0.03))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
