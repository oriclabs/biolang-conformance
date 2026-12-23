// NIST's Michelso: summary statistics. Michelso.csv has NIST's numbers.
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
	data := must(bl.ReadCsv("Michelso.csv"))
	y := must(bl.Col(data, "y"))
	m := must(bl.Mean(y))
	var products, squares []float64
	for i, v := range y {
		d := v.(float64) - m
		squares = append(squares, d*d)
		if i > 0 {
			products = append(products, d*(y[i-1].(float64)-m))
		}
	}
	above := must(bl.Sum(products)).(float64)
	below := must(bl.Sum(squares)).(float64)

	fmt.Println("mean", m)
	fmt.Println("standard deviation", must(bl.Stdev(y)))
	fmt.Println("autocorrelation", above/below)
}
