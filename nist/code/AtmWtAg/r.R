# NIST's AtmWtAg: one-way analysis of variance. AtmWtAg.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("AtmWtAg.csv")
result <- bl$anova(unname(as.list(data)))

cat("degrees of freedom between", format(result$df_between, digits = 17), "\n")
cat("degrees of freedom within", format(result$df_within, digits = 17), "\n")
cat("sum of squares between", format(result$ss_between, digits = 17), "\n")
cat("sum of squares within", format(result$ss_within, digits = 17), "\n")
cat("F statistic", format(result$f_statistic, digits = 17), "\n")
cat("R squared", format(result$eta_squared, digits = 17), "\n")
