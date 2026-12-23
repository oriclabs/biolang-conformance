// NIST's Gauss3: nonlinear regression. Gauss3.csv has NIST's numbers.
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
	data := must(bl.ReadCsv("Gauss3.csv"))
	x := must(bl.Col(data, "x"))
	y := must(bl.Col(data, "y"))
	// The model is written in BioLang: the engine calls it for every point.
	model := must(bl.Eval("|x, b| b[0]*exp(-b[1]*x) + b[2]*exp(-(x - b[3])**2 / b[4]**2) + b[5]*exp(-(x - b[6])**2 / b[7]**2)"))

	for _, start := range [][]float64{{96.0, 0.0096, 80.0, 110.0, 25.0, 74.0, 139.0, 25.0}, {94.9, 0.009, 90.1, 113.0, 20.0, 73.8, 140.0, 20.0}} {
		fit := must(bl.Nls(x, y, model, start))
		fmt.Println("parameters", fit["params"])
		fmt.Println("standard errors", fit["std_errors"])
		fmt.Println("residual sum of squares", fit["rss"])
	}
}
