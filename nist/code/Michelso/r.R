# NIST's Michelso: summary statistics. Michelso.csv has NIST's numbers.
library(biolang)

data <- bl$read_csv("Michelso.csv")
y <- data$y
m <- bl$mean(y)
d <- y - m
products <- d[-1] * d[-length(d)]

cat("mean", format(m, digits = 17), "\n")
cat("standard deviation", format(bl$stdev(y), digits = 17), "\n")
cat("autocorrelation", format(bl$sum(products) / bl$sum(d^2), digits = 17), "\n")
