// Reads each file of jobs.txt with the Go module and saves the rows as JSON.
package main

import (
	"encoding/json"
	"fmt"
	"log"
	"math"
	"os"
	"strings"

	biolang "github.com/oriclabs/biolang/sdk/go"
)

func must[T any](value T, err error) T {
	if err != nil {
		log.Fatal(err)
	}
	return value
}

func rows(bl *biolang.Session, kind, path, reference string) (any, error) {
	var table biolang.Table
	var err error
	switch kind {
	case "vcf":
		variants, err := bl.ReadVcf(path)
		if err != nil {
			return nil, err
		}
		found, err := bl.Call("variant_rows", variants)
		if err != nil {
			return nil, err
		}
		for _, row := range found.([]any) { // JSON has no infinity: write it as text
			if q, is := row.([]any)[5].(float64); is && (math.IsInf(q, 0) || math.IsNaN(q)) {
				row.([]any)[5] = fmt.Sprint(q)
			}
		}
		return found, nil
	case "sam":
		table, err = bl.ReadSam(path)
	case "bam":
		table, err = bl.ReadBam(path)
	case "cram":
		table, err = bl.ReadCram(path, map[string]any{"reference": reference})
	case "fasta":
		table, err = bl.ReadFasta(path)
	case "fastq":
		table, err = bl.ReadFastq(path)
	}
	if err != nil {
		return nil, err
	}
	if kind == "sam" || kind == "bam" || kind == "cram" {
		table = must(bl.Select(table, "qname", "flag", "rname", "pos", "mapq", "cigar", "rnext", "pnext", "tlen", "seq", "qual"))
	}
	return map[string]any{"columns": table.Columns, "rows": table.Rows}, nil
}

func main() {
	bl := must(must(biolang.Open(os.Getenv("BIOLANG_LIBRARY"))).Session())
	defer bl.Close()
	must(bl.Eval(string(must(os.ReadFile("variants.bl")))))
	for _, line := range strings.Split(strings.TrimSpace(string(must(os.ReadFile("jobs.txt")))), "\n") {
		job := strings.Split(line, "\t")
		result := map[string]any{}
		if found, err := rows(bl, job[0], job[1], job[3]); err != nil {
			result["error"] = err.Error()
		} else {
			result["rows"] = found
		}
		if err := os.WriteFile(job[2], must(json.Marshal(result)), 0o644); err != nil {
			log.Fatal(err)
		}
	}
}
