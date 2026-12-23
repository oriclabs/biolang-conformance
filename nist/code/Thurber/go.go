// NIST's Thurber: nonlinear regression. Thurber.csv has NIST's numbers.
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
	data := must(bl.ReadCsv("Thurber.csv"))
	x := must(bl.Col(data, "x"))
	y := must(bl.Col(data, "y"))
	// The model is written in BioLang: the engine calls it for every point.
	model := must(bl.Eval("|x, b| (b[0] + b[1]*x + b[2]*x**2 + b[3]*x**3) / (1 + b[4]*x + b[5]*x**2 + b[6]*x**3)"))

	for _, start := range [][]float64{{1300.0, 1500.0, 500.0, 75.0, 1.0, 0.4, 0.05}, {1000.0, 1000.0, 400.0, 40.0, 0.7, 0.3, 0.03}} {
		fit := must(bl.Nls(x, y, model, start))
		fmt.Println("parameters", fit["params"])
		fmt.Println("standard errors", fit["std_errors"])
		fmt.Println("residual sum of squares", fit["rss"])
	}
}
