# NIST's Gauss1: nonlinear regression. Gauss1.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Gauss1.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0]*exp(-b[1]*x) + b[2]*exp(-(x - b[3])**2 / b[4]**2) + b[5]*exp(-(x - b[6])**2 / b[7]**2)")

for (start in list(c(94.0, 0.0105, 99.0, 63.0, 25.0, 71.0, 180.0, 20.0), c(97.0, 0.009, 100.0, 65.0, 20.0, 70.0, 178.0, 16.5))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
