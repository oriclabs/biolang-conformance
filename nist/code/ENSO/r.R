# NIST's ENSO: nonlinear regression. ENSO.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("ENSO.csv")
x <- data$x
# The model is written in BioLang: the engine calls it for every point.
model <- bl_eval("|x, b| b[0] + b[1]*cos(2*3.141592653589793*x/12) + b[2]*sin(2*3.141592653589793*x/12) + b[4]*cos(2*3.141592653589793*x/b[3]) + b[5]*sin(2*3.141592653589793*x/b[3]) + b[7]*cos(2*3.141592653589793*x/b[6]) + b[8]*sin(2*3.141592653589793*x/b[6])")

for (start in list(c(10.0, 3.0, 0.5, 44.0, -1.5, 0.5, 26.0, -0.1, 1.5), c(11.0, 3.0, 0.5, 40.0, -0.7, -1.3, 25.0, -0.3, 1.4))) {
  fit <- bl$nls(x, data$y, model, start)
  cat("parameters", format(fit$params, digits = 17), "\n")
  cat("standard errors", format(fit$std_errors, digits = 17), "\n")
  cat("residual sum of squares", format(fit$rss, digits = 17), "\n")
}
