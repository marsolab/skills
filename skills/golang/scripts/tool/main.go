// Command go-skill runs from a target project, independently of its module graph.
package main

import (
	"context"
	"encoding/json/jsontext"
	"encoding/json/v2"
	"errors"
	"flag"
	"fmt"
	"os"
	"os/exec"
	"os/signal"
	"path/filepath"
	"slices"
	"strings"
	"time"
)

type options struct {
	workspace, standalone        bool
	race, cover, shuffle, fresh  bool
	requireIntegration           bool
	compact, preview, failLegacy bool
	generate, vuln               bool
	count                        int
	timeout                      time.Duration
	baseline, candidate          string
	integration, minGo, reviewed string
}

func diagnose(message any) {
	if _, err := fmt.Fprintln(os.Stderr, message); err != nil {
		return
	}
}

func main() {
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt)
	status := run(ctx, os.Args[1:])
	stop()
	os.Exit(status)
}

func run(ctx context.Context, args []string) int {
	if len(args) == 1 && slices.Contains([]string{"-h", "--help", "help"}, args[0]) {
		if _, err := fmt.Fprintln(os.Stdout, "usage: go-skill {inspect|lint|json-audit|test|verify|benchmark} [flags] [directory]"); err != nil {
			return 2
		}
		return 0
	}
	if len(args) == 0 || !slices.Contains([]string{"inspect", "lint", "json-audit", "test", "verify", "benchmark"}, args[0]) {
		diagnose("usage: go-skill {inspect|lint|json-audit|test|verify|benchmark} [flags] [directory]")
		return 2
	}
	mode := args[0]
	f := flag.NewFlagSet(mode, flag.ContinueOnError)
	var o options
	f.BoolVar(&o.compact, "json", false, "compact JSON instead of indented JSON")
	f.DurationVar(&o.timeout, "timeout", 10*time.Minute, "overall deadline")
	if mode == "benchmark" {
		f.StringVar(&o.baseline, "baseline", "", "Go benchmark output before")
		f.StringVar(&o.candidate, "candidate", "", "Go benchmark output after")
	} else {
		f.BoolVar(&o.workspace, "workspace", false, "use enclosing workspace or discover modules recursively")
	}
	if mode == "json-audit" {
		f.StringVar(&o.reviewed, "apply-reviewed", "", "apply an exact reviewed preview diff in one module")
		f.BoolVar(&o.preview, "preview", false, "emit reviewable v1 import migration patches without editing files")
	}
	if mode == "verify" || mode == "json-audit" {
		f.BoolVar(&o.failLegacy, "fail-legacy", false, "fail on owned legacy codec imports")
	}
	if mode == "verify" {
		f.BoolVar(&o.generate, "generate", false, "run go generate on a disposable copy of a trusted project")
		f.BoolVar(&o.vuln, "vuln", false, "run installed govulncheck")
		f.StringVar(&o.minGo, "minimum-toolchain", "", "also test with exact Go toolchain, e.g. go1.23.12")
	}
	if mode == "verify" || mode == "test" {
		f.BoolVar(&o.race, "race", false, "require the race detector")
		f.BoolVar(&o.cover, "cover", false, "record per-package coverage")
		f.BoolVar(&o.shuffle, "shuffle", false, "shuffle tests")
		f.BoolVar(&o.standalone, "standalone", false, "also run with GOWORK=off")
		f.BoolVar(&o.fresh, "fresh", false, "disable test caching")
		f.IntVar(&o.count, "count", 0, "test repetition count (positive disables cache)")
		f.StringVar(&o.integration, "integration", "Integration", "substring identifying integration tests")
		f.BoolVar(&o.requireIntegration, "require-integration", false, "require fresh passing integration tests per module and reject skips")
	}
	if err := f.Parse(args[1:]); err != nil {
		if errors.Is(err, flag.ErrHelp) {
			return 0
		}
		return 2
	}
	if f.NArg() > 1 || o.timeout <= 0 || o.count < 0 || mode == "benchmark" && f.NArg() != 0 || o.requireIntegration && o.integration == "" {
		f.Usage()
		return 2
	}
	ctx, cancel := context.WithTimeout(ctx, o.timeout)
	defer cancel()
	result, ok, err := dispatch(ctx, mode, f.Arg(0), o)
	if err == nil {
		err = ctx.Err()
	}
	if err != nil {
		diagnose(err)
		return 2
	}
	data, err := json.Marshal(result, jsontext.Multiline(!o.compact))
	if err != nil {
		diagnose(err)
		return 2
	}
	if _, err = os.Stdout.Write(append(data, '\n')); err != nil {
		return 2
	}
	if !ok {
		return 1
	}
	return 0
}

func dispatch(ctx context.Context, mode, dir string, o options) (any, bool, error) {
	if mode == "benchmark" {
		return compare(ctx, o)
	}
	root, err := filepath.Abs(dir)
	if err != nil {
		return nil, false, err
	}
	root, err = filepath.EvalSymlinks(root)
	if err != nil {
		return nil, false, err
	}
	dirs, err := modules(ctx, root, o.workspace)
	if err != nil {
		return nil, false, err
	}
	if o.reviewed != "" && (o.preview || len(dirs) != 1) {
		return nil, false, errors.New("apply one reviewed module separately from preview")
	}
	results := map[string]any{}
	var total totals
	passed := true
	for _, d := range dirs {
		if err := ctx.Err(); err != nil {
			return nil, false, err
		}
		var report any
		ok := true
		switch mode {
		case "lint":
			g := execute(ctx, d, "golangci-lint", "run", "./...")
			report = g
			ok = g.Status == "passed"
		case "inspect":
			report, err = inspect(ctx, d)
		case "json-audit":
			var a auditReport
			a, err = audit(d, o.preview || o.reviewed != "")
			if err == nil && o.reviewed != "" {
				if err = applyReviewed(ctx, d, o.reviewed, a); err == nil {
					a, err = audit(d, false)
				}
			}
			report = a
			ok = !o.failLegacy || a.Legacy == 0
		case "test", "verify":
			checks, success := check(ctx, d, o, mode == "verify")
			total.add(checks["test"].(tests))
			report, ok = checks, success
		}
		if err != nil {
			return nil, false, fmt.Errorf("%s: %w", d, err)
		}
		results[d] = report
		passed = passed && ok
	}
	result := map[string]any{"command": mode, "modules": results, "ok": passed}
	if mode == "test" || mode == "verify" {
		result["summary"] = total
	}
	return result, passed, nil
}

func command(ctx context.Context, dir string, env []string, name string, args ...string) *exec.Cmd {
	cmd := exec.CommandContext(ctx, name, args...) // #nosec G204 G702 -- fixed tools, separate arguments, no shell
	cmd.Dir = dir
	cmd.Env = append(cmd.Environ(), env...)
	cmd.WaitDelay = 3 * time.Second
	return cmd
}

func output(ctx context.Context, dir string, name string, args ...string) ([]byte, error) {
	data, err := command(ctx, dir, nil, name, args...).Output()
	var exit *exec.ExitError
	if errors.As(err, &exit) {
		err = fmt.Errorf("%s %s: %w: %s", name, strings.Join(args, " "), err, exit.Stderr)
	}
	return data, err
}

func file(path string) bool {
	info, e := os.Stat(path) // #nosec G703 -- local CLI accepts user-selected project paths
	return e == nil && info.Mode().IsRegular()
}

func modules(ctx context.Context, root string, all bool) ([]string, error) {
	work := filepath.Join(root, "go.work")
	if all && !file(work) {
		data, err := output(ctx, root, "go", "env", "GOWORK")
		if err != nil {
			return nil, err
		}
		work = strings.TrimSpace(string(data))
	}
	var dirs []string
	if file(work) {
		data, err := output(ctx, filepath.Dir(work), "go", "work", "edit", "-json", work)
		if err != nil {
			return nil, err
		}
		var w struct{ Use []struct{ DiskPath string } }
		if err = json.Unmarshal(data, &w); err != nil {
			return nil, err
		}
		for _, m := range w.Use {
			d := m.DiskPath
			if !filepath.IsAbs(d) {
				d = filepath.Join(filepath.Dir(work), d)
			}
			d, err = filepath.EvalSymlinks(d)
			if err != nil {
				return nil, err
			}
			if !file(filepath.Join(d, "go.mod")) {
				return nil, fmt.Errorf("missing go.mod in %s", d)
			}
			dirs = append(dirs, d)
		}
	} else if all {
		err := filepath.WalkDir(root, func(p string, e os.DirEntry, err error) error { // #nosec G703 -- explicit workspace root
			if err != nil {
				return err
			}
			if e.IsDir() && p != root && skipDir(e.Name()) {
				return filepath.SkipDir
			}
			if e.Name() == "go.mod" && e.Type().IsRegular() {
				dirs = append(dirs, filepath.Dir(p))
			}
			return nil
		})
		if err != nil {
			return nil, err
		}
	} else if file(filepath.Join(root, "go.mod")) {
		dirs = []string{root}
	}
	if len(dirs) == 0 {
		return nil, fmt.Errorf("no modules in %s (use --workspace for a monorepo)", root)
	}
	slices.Sort(dirs)
	return slices.Compact(dirs), nil
}

func skipDir(name string) bool {
	return strings.HasPrefix(name, ".") || name == "node_modules" || name == "testdata" || name == "vendor"
}
