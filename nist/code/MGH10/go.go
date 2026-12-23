// NIST's MGH10: nonlinear regression. MGH10.csv has NIST's numbers.
// From the second start nls stops with an error: it finds no answer there.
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
	data := must(bl.ReadCsv("MGH10.csv"))
	x := must(bl.Col(data, "x"))
	y := must(bl.Col(data, "y"))
	// The model is written in BioLang: the engine calls it for every point.
	model := must(bl.Eval("|x, b| b[0] * exp(b[1] / (x + b[2]))"))

	for _, start := range [][]float64{{0.02, 4000.0, 250.0}, {2.0, 400000.0, 25000.0}} {
		fit := must(bl.Nls(x, y, model, start))
		fmt.Println("parameters", fit["params"])
		fmt.Println("standard errors", fit["std_errors"])
		fmt.Println("residual sum of squares", fit["rss"])
	}
}
