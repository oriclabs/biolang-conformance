// NIST's Norris: linear regression. Norris.csv has NIST's numbers.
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
	data := must(bl.ReadCsv("Norris.csv"))
	fit := must(bl.Lm(must(bl.Col(data, "x")), must(bl.Col(data, "y"))))

	fmt.Println("coefficients", fit["intercept"], fit["slope"])
	fmt.Println("standard error of the slope", fit["std_error"])
	fmt.Println("R squared", fit["r_squared"])
}
