# NIST's Lanczos2: nonlinear regression. Lanczos2.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Lanczos2.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0]*exp(-b[1]*x) + b[2]*exp(-b[3]*x) + b[4]*exp(-b[5]*x)")

for (start in list(c(0.5, 0.7, 3.6, 4.2, 4.0, 6.3), c(1.2, 0.3, 5.6, 5.5, 6.5, 7.6))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
