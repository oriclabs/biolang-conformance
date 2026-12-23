// NIST's SmLs04: one-way analysis of variance. SmLs04.csv has NIST's numbers.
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
	data := must(bl.ReadCsv("SmLs04.csv"))
	var groups []any
	for _, g := range []string{"group1", "group2", "group3", "group4", "group5", "group6", "group7", "group8", "group9"} {
		groups = append(groups, must(bl.Col(data, g)))
	}
	result := must(bl.Anova(groups))

	fmt.Println("degrees of freedom between", result["df_between"])
	fmt.Println("degrees of freedom within", result["df_within"])
	fmt.Println("sum of squares between", result["ss_between"])
	fmt.Println("sum of squares within", result["ss_within"])
	fmt.Println("F statistic", result["f_statistic"])
	fmt.Println("R squared", result["eta_squared"])
}
