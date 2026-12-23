package main

import (
	"bufio"
	"context"
	"errors"
	"fmt"
	"math"
	"os"
	"os/exec"
	"slices"
	"strconv"
	"strings"
)

type sample struct {
	N      int
	Median float64
}
type change struct {
	Before, After sample
	Percent       *float64
}

func parseBench(name string) (samples map[string]sample, resultErr error) {
	f, err := os.Open(name) // #nosec G304 -- local benchmark path specified by operator
	if err != nil {
		return nil, err
	}
	defer func() { resultErr = errors.Join(resultErr, f.Close()) }()
	values := map[string][]float64{}
	scanner := bufio.NewScanner(f)
	pkg := ""
	for scanner.Scan() {
		fields := strings.Fields(scanner.Text())
		if len(fields) < 2 {
			continue
		}
		if fields[0] == "pkg:" {
			pkg = fields[1]
			continue
		}
		if !strings.HasPrefix(fields[0], "Benchmark") || len(fields) < 4 {
			continue
		}
		if _, err = strconv.Atoi(fields[1]); err != nil {
			continue
		}
		for i := 2; i+1 < len(fields); i += 2 {
			val, e := strconv.ParseFloat(fields[i], 64)
			if e != nil || math.IsNaN(val) || math.IsInf(val, 0) {
				return nil, fmt.Errorf("invalid measurement %q", fields[i])
			}
			k := strings.TrimSpace(pkg + " " + fields[0] + " " + fields[i+1])
			values[k] = append(values[k], val)
		}
	}
	if err = scanner.Err(); err != nil {
		return nil, err
	}
	if len(values) == 0 {
		return nil, fmt.Errorf("no benchmark samples in %s", name)
	}
	out := map[string]sample{}
	for k, v := range values {
		slices.Sort(v)
		out[k] = sample{len(v), (v[len(v)/2] + v[(len(v)-1)/2]) / 2}
	}
	return out, nil
}

func compare(ctx context.Context, o options) (any, bool, error) {
	before, err := parseBench(o.baseline)
	if err != nil {
		return nil, false, err
	}
	after, err := parseBench(o.candidate)
	if err != nil {
		return nil, false, err
	}
	changes := map[string]change{}
	for k, b := range before {
		a := after[k]
		row := change{Before: b, After: a}
		if b.Median != 0 && a.N > 0 {
			v := 100 * (a.Median/b.Median - 1)
			row.Percent = &v
		}
		changes[k] = row
	}
	for k, a := range after {
		if _, exists := before[k]; !exists {
			changes[k] = change{After: a}
		}
	}
	stat := "unavailable, descriptive medians only"
	if _, err := exec.LookPath("benchstat"); err == nil {
		data, err := output(ctx, ".", "benchstat", "--", o.baseline, o.candidate)
		if err != nil {
			return nil, false, err
		}
		stat = string(data)
	}
	return map[string]any{"measurements": changes, "benchstat": stat}, true, nil
}
