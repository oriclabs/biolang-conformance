# NIST's Gauss3: nonlinear regression. Gauss3.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Gauss3.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0]*exp(-b[1]*x) + b[2]*exp(-(x - b[3])**2 / b[4]**2) + b[5]*exp(-(x - b[6])**2 / b[7]**2)")

for (start in list(c(96.0, 0.0096, 80.0, 110.0, 25.0, 74.0, 139.0, 25.0), c(94.9, 0.009, 90.1, 113.0, 20.0, 73.8, 140.0, 20.0))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
