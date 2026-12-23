# NIST's Gauss2: nonlinear regression. Gauss2.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Gauss2.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0]*exp(-b[1]*x) + b[2]*exp(-(x - b[3])**2 / b[4]**2) + b[5]*exp(-(x - b[6])**2 / b[7]**2)")

for (start in list(c(98.0, 0.0105, 103.0, 105.0, 20.0, 73.0, 150.0, 20.0), c(96.0, 0.009, 103.0, 106.0, 18.0, 72.0, 151.0, 18.0))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
