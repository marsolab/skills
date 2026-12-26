package main

import (
	"bufio"
	"bytes"
	"context"
	"encoding/json/v2"
	"errors"
	"fmt"
	"go/ast"
	"go/format"
	"go/token"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"strings"
)

type counts struct{ Passed, Failed, Skipped int }
type totals struct {
	Modules, Packages, EmptyPackages, CachedPackages, FailedModules int
	Tests, Integration                                              counts
}

func (t *totals) add(r tests) {
	t.Modules++
	t.Packages += r.Packages
	t.EmptyPackages += len(r.Empty)
	t.CachedPackages += len(r.Cached)
	if r.Status != "passed" {
		t.FailedModules++
	}
	t.Tests.add(r.Tests)
	t.Integration.add(r.Integration)
}

func (c *counts) add(other counts) {
	c.Passed += other.Passed
	c.Failed += other.Failed
	c.Skipped += other.Skipped
}

type tests struct {
	SkipDetails                                                  map[string]string
	lastOutput                                                   map[string]string
	Status                                                       string
	Race                                                         string
	Tests, Integration                                           counts
	Packages                                                     int
	Empty, Cached, BuildFailures, FailedPackages, Skipped, Seeds []string
	Coverage                                                     map[string]string
	Diagnostics                                                  string
}
type event struct{ Package, Test, Action, Output, FailedBuild, ImportPath string }

func (r *tests) record(e event, match string) {
	id := e.Package + "/" + e.Test
	if e.Test != "" {
		if e.Action == "output" {
			line := strings.TrimSpace(e.Output)
			if line != "" && !strings.HasPrefix(line, "---") && !strings.HasPrefix(line, "===") {
				r.lastOutput[id] = line
			}
		}
		counters := []*counts{&r.Tests}
		if match != "" && strings.Contains(e.Test, match) {
			counters = append(counters, &r.Integration)
		}
		for _, c := range counters {
			switch e.Action {
			case "pass":
				c.Passed++
			case "fail":
				c.Failed++
			case "skip":
				c.Skipped++
			}
		}
		if e.Action == "skip" {
			r.Skipped = append(r.Skipped, id)
			r.SkipDetails[id] = r.lastOutput[id]
		}
		if e.Action == "pass" || e.Action == "fail" || e.Action == "skip" {
			delete(r.lastOutput, id)
		}
	}
	if e.Action == "build-fail" {
		r.BuildFailures = append(r.BuildFailures, e.ImportPath)
	}
	if e.Test == "" {
		switch e.Action {
		case "pass", "fail", "skip":
			r.Packages++
			if e.Action == "fail" {
				r.FailedPackages = append(r.FailedPackages, e.Package)
			}
			if e.FailedBuild != "" {
				r.BuildFailures = append(r.BuildFailures, e.FailedBuild)
			}
		case "output":
			line := strings.TrimSpace(e.Output)
			if strings.HasPrefix(line, "ok") && strings.Contains(line, "(cached)") {
				r.Cached = append(r.Cached, e.Package)
			}
			if strings.Contains(line, "[no test files]") {
				r.Empty = append(r.Empty, e.Package)
			}
			if strings.HasPrefix(line, "-test.shuffle ") {
				r.Seeds = append(r.Seeds, line)
			}
			if _, tail, found := strings.Cut(line, "coverage: "); found {
				r.Coverage[e.Package] = tail
			}
		}
	}
	if e.Action == "build-output" || e.Action == "output" {
		r.Diagnostics = tail(r.Diagnostics + e.Output)
	}
}
func tail(s string) string { return s[max(0, len(s)-8192):] }

func runTests(ctx context.Context, dir string, o options, env []string) tests {
	r := tests{SkipDetails: map[string]string{}, lastOutput: map[string]string{}, Status: "failed", Race: "not requested", Coverage: map[string]string{}}
	args := []string{"test", "-json"}
	if o.race {
		args = append(args, "-race")
		r.Race = "failed or unavailable"
	}
	if o.cover {
		args = append(args, "-cover")
	}
	if o.shuffle {
		args = append(args, "-shuffle=on")
	}
	if o.count > 0 {
		args = append(args, fmt.Sprintf("-count=%d", o.count))
	} else if o.fresh || o.requireIntegration {
		args = append(args, "-count=1")
	}
	cmd := command(ctx, dir, env, "go", append(args, "./...")...)
	var stderr bytes.Buffer
	cmd.Stderr = &stderr
	pipe, err := cmd.StdoutPipe()
	if err != nil {
		r.Diagnostics = err.Error()
		return r
	}
	if err = cmd.Start(); err != nil {
		r.Diagnostics = err.Error()
		return r
	}
	scanner := bufio.NewScanner(pipe)
	scanner.Buffer(nil, 4<<20)
	for scanner.Scan() {
		var e event
		if err = json.Unmarshal(scanner.Bytes(), &e); err != nil {
			break
		}
		r.record(e, o.integration)
	}
	if err == nil {
		err = scanner.Err()
	}
	if err != nil {
		err = errors.Join(err, pipe.Close())
	}
	wait := cmd.Wait()
	if err == nil {
		err = wait
	}
	if err != nil {
		r.Diagnostics = tail(r.Diagnostics + stderr.String() + "\n" + err.Error())
		return r
	}
	if r.Packages == 0 {
		r.Diagnostics = "no packages reported"
		return r
	}
	r.Diagnostics = stderr.String()
	if o.race {
		switch {
		case r.Tests.Passed == 0:
			r.Race = "no passing tests"
		case len(r.Cached) > 0:
			r.Race = "passed with cached results"
		default:
			r.Race = "passed"
		}
	}
	if o.requireIntegration && (r.Integration.Passed == 0 || r.Integration.Skipped > 0) {
		r.Diagnostics += "required integration tests missing or skipped"
		return r
	}
	r.Status = "passed"
	return r
}

type gate struct{ Status, Detail string }

func execute(ctx context.Context, dir string, name string, args ...string) gate {
	data, err := command(ctx, dir, nil, name, args...).CombinedOutput()
	if err != nil {
		return gate{"failed", tail(string(data) + "\n" + err.Error())}
	}
	return gate{"passed", tail(string(data))}
}
func check(ctx context.Context, dir string, o options, verify bool) (map[string]any, bool) {
	reports := map[string]any{}
	ok := true
	test := func(key string, env ...string) {
		r := runTests(ctx, dir, o, env)
		reports[key] = r
		ok = ok && r.Status == "passed"
	}
	test("test")
	if o.standalone {
		test("standalone", "GOWORK=off")
	}
	if !verify {
		return reports, ok
	}
	put := func(key string, g gate) {
		reports[key] = g
		if g.Status == "failed" {
			ok = false
		}
	}
	skipped := gate{"skipped", "not requested"}
	put("minimum", skipped)
	if o.minGo != "" {
		if !regexp.MustCompile(`^go1\.\d+\.\d+$`).MatchString(o.minGo) {
			put("minimum", gate{"failed", "use an exact Go version"})
		} else {
			test("minimum", "GOWORK=off", "GOTOOLCHAIN="+o.minGo)
		}
	}
	put("vet", execute(ctx, dir, "go", "vet", "./..."))
	put("dependencies", execute(ctx, dir, "go", "mod", "verify"))
	put("format", formatCheck(dir))
	a, err := audit(dir, false)
	if err != nil {
		put("json", gate{"failed", err.Error()})
	} else {
		reports["json"] = a
		if o.failLegacy && a.Legacy > 0 {
			ok = false
		}
	}
	if _, err := exec.LookPath("golangci-lint"); err == nil {
		put("lint", execute(ctx, dir, "golangci-lint", "run", "./..."))
	} else {
		put("lint", gate{"skipped", "golangci-lint unavailable"})
	}
	put("vulnerabilities", skipped)
	if o.vuln {
		put("vulnerabilities", execute(ctx, dir, "govulncheck", "./..."))
	}
	put("generated", skipped)
	if o.generate {
		put("generated", generated(ctx, dir))
	}
	return reports, ok
}

func formatCheck(dir string) gate {
	var bad []string
	err := walk(dir, func(p string, f *ast.File, fs *token.FileSet, data []byte) error {
		if ast.IsGenerated(f) {
			return nil
		}
		formatted, err := format.Source(data)
		if err != nil {
			return err
		}
		if !bytes.Equal(formatted, data) {
			bad = append(bad, p)
		}
		return nil
	})
	if err != nil {
		return gate{"failed", err.Error()}
	}
	if len(bad) > 0 {
		return gate{"failed", strings.Join(bad, "\n")}
	}
	return gate{"passed", ""}
}

func generated(ctx context.Context, dir string) (result gate) {
	fail := func(err error) gate { return gate{"failed", err.Error()} }
	tmp, err := os.MkdirTemp("", "go-skill-*")
	if err != nil {
		return fail(err)
	}
	defer func() {
		if e := os.RemoveAll(tmp); e != nil {
			result = fail(e)
		}
	}()
	if rel, e := filepath.Rel(dir, tmp); e == nil && filepath.IsLocal(rel) {
		return fail(errors.New("temporary directory inside module"))
	}
	// Compare against the working files, including uncommitted inputs.
	copyDir := filepath.Join(tmp, "module")
	if err = os.CopyFS(copyDir, os.DirFS(dir)); err != nil {
		return fail(err)
	}
	cmd := command(ctx, copyDir, []string{"GOWORK=off"}, "go", "generate", "./...")
	if data, err := cmd.CombinedOutput(); err != nil {
		return gate{"failed", tail(string(data) + err.Error())}
	}
	return execute(ctx, tmp, "git", "diff", "--no-index", "--name-status", "--", dir, copyDir)
}
