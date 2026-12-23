// NIST's Filip: linear regression. Filip.csv has NIST's numbers.
// Its columns x2 and on are the powers of x.
package main

import (
	"fmt"
	"log"
	"os"

	biolang "github.com/oriclabs/biolang/sdk/go"
)

// must gives the value, or stops the program on an error.
func must[T any](value T, err error) T {
	if err != nil {
		log.Fatal(err)
	}
	return value
}

func main() {
	bl := must(must(biolang.Open(os.Getenv("BIOLANG_LIBRARY"))).Session())
	defer bl.Close()
	data := must(bl.ReadCsv("Filip.csv"))
	fit := must(bl.Lm("y ~ x + x2 + x3 + x4 + x5 + x6 + x7 + x8 + x9 + x10", data))

	fmt.Println("coefficients", fit["coefficients"])
	fmt.Println("standard errors", fit["std_errors"])
	fmt.Println("R squared", fit["r_squared"])
	fmt.Println("F statistic", fit["f_statistic"])
}
