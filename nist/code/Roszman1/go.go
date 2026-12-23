// NIST's Roszman1: nonlinear regression. Roszman1.csv has NIST's numbers.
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
	data := must(bl.ReadCsv("Roszman1.csv"))
	x := must(bl.Col(data, "x"))
	y := must(bl.Col(data, "y"))
	// The model is written in BioLang: the engine calls it for every point.
	model := must(bl.Eval("|x, b| b[0] - b[1]*x - atan(b[2] / (x - b[3])) / 3.141592653589793"))

	for _, start := range [][]float64{{0.2, -5e-06, 1200.0, -150.0}, {0.1, -1e-05, 1000.0, -100.0}} {
		fit := must(bl.Nls(x, y, model, start))
		fmt.Println("parameters", fit["params"])
		fmt.Println("standard errors", fit["std_errors"])
		fmt.Println("residual sum of squares", fit["rss"])
	}
}
