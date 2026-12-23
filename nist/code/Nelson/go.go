// NIST's Nelson: nonlinear regression. Nelson.csv has NIST's numbers.
// NIST fits the logarithm of y, the column log_y.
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
	data := must(bl.ReadCsv("Nelson.csv"))
	x1, x2 := must(bl.Col(data, "x1")), must(bl.Col(data, "x2"))
	var x [][]any
	for i := range x1 {
		x = append(x, []any{x1[i], x2[i]})
	}
	y := must(bl.Col(data, "log_y"))
	// The model is written in BioLang: the engine calls it for every point.
	model := must(bl.Eval("|x, b| b[0] - b[1]*x[0] * exp(-b[2]*x[1])"))

	for _, start := range [][]float64{{2.5, 5e-09, -0.05}, {2.0, 0.0001, -0.01}} {
		fit := must(bl.Nls(x, y, model, start))
		fmt.Println("parameters", fit["params"])
		fmt.Println("standard errors", fit["std_errors"])
		fmt.Println("residual sum of squares", fit["rss"])
	}
}
