# NIST's Eckerle4: nonlinear regression. Eckerle4.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Eckerle4.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| (b[0]/b[1]) * exp(-0.5 * ((x - b[2])/b[1])**2)")

for (start in list(c(1.5, 5.0, 450.0), c(1.0, 10.0, 500.0))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
