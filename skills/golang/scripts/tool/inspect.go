package main

import (
	"bytes"
	"context"
	"encoding/json/v2"
	"errors"
	"fmt"
	"go/ast"
	"go/parser"
	"go/token"
	"os"
	"os/exec"
	"path/filepath"
	"reflect"
	"slices"
	"strconv"
	"strings"
)

type source struct {
	Path      string
	Generated bool
	Tags      []string
	Imports   []string
}
type module struct {
	Module        struct{ Path string }
	Go, Toolchain string
	Require       []struct{ Path, Version string }
}

func inspect(ctx context.Context, dir string) (any, error) {
	var env map[string]string
	var mod module
	for _, q := range []struct {
		args []string
		dest any
	}{
		{[]string{"env", "-json", "GOMOD", "GOWORK", "GOOS", "GOARCH", "CGO_ENABLED", "GOVERSION", "GOEXPERIMENT"}, &env},
		{[]string{"mod", "edit", "-json"}, &mod},
	} {
		data, err := output(ctx, dir, "go", q.args...)
		if err != nil {
			return nil, err
		}
		if err = json.Unmarshal(data, q.dest); err != nil {
			return nil, err
		}
	}
	files := []source{}
	libraries := map[string]bool{}
	tests := 0
	err := walk(dir, func(path string, f *ast.File, fs *token.FileSet, src []byte) error {
		item := source{Path: path, Generated: ast.IsGenerated(f)}
		if strings.HasSuffix(path, "_test.go") {
			tests++
		}
		for _, imp := range f.Imports {
			name := unquote(imp.Path.Value)
			item.Imports = append(item.Imports, name)
			for _, lib := range []string{
				"github.com/sourcegraph/conc",
				"github.com/maxatome/go-testdeep",
				"github.com/go-chi/chi",
				"github.com/jackc/pgx",
				"github.com/pressly/goose",
				"github.com/stretchr/testify",
				"github.com/gin-gonic/gin",
				"golang.org/x/sync/errgroup",
				"go.opentelemetry.io/otel",
				"github.com/mattn/go-sqlite3",
				"modernc.org/sqlite",
				"net/http",
				"log/slog",
			} {
				if name == lib || strings.HasPrefix(name, lib+"/") {
					libraries[lib] = true
				}
			}
		}
		for _, cg := range f.Comments {
			for _, c := range cg.List {
				if strings.HasPrefix(c.Text, "//go:build ") {
					item.Tags = append(item.Tags, c.Text)
				}
			}
		}
		files = append(files, item)
		return nil
	})
	if err != nil {
		return nil, err
	}
	tools := map[string]bool{}
	for _, name := range []string{"gopls", "golangci-lint", "goimports", "govulncheck", "benchstat", "sqlc", "goose", "dlv"} {
		_, err := exec.LookPath(name)
		tools[name] = err == nil
	}
	var config []string
	for p := dir; ; p = filepath.Dir(p) {
		for _, name := range []string{
			"Makefile",
			"Taskfile.yml",
			"mise.toml",
			".mise.toml",
			".golangci.yml",
			".golangci.yaml",
			".golangci.toml",
			".golangci.json",
			".gitlab-ci.yml",
			"Jenkinsfile",
			"go.work",
			"vendor/modules.txt",
		} {
			if file(filepath.Join(p, name)) {
				config = append(config, filepath.Join(p, name))
			}
		}
		workflows, e := filepath.Glob(filepath.Join(p, ".github/workflows/*.y*ml"))
		if e != nil {
			return nil, e
		}
		config = append(config, workflows...)
		if _, err := os.Stat(filepath.Join(p, ".git")); err == nil || filepath.Dir(p) == p { // #nosec G703 -- stop lookup at local repository boundary
			break
		}
	}
	packages, err := output(ctx, dir, "go", "list", "-find", "./...")
	if err != nil {
		return nil, err
	}
	return map[string]any{
		"env": env, "module": mod,
		"packages": strings.Fields(string(packages)),
		"files":    files, "test_files": tests, "libraries": libraries,
		"tools": tools, "configuration": config,
	}, nil
}

func walk(dir string, visit func(string, *ast.File, *token.FileSet, []byte) error) error {
	root, err := os.OpenRoot(dir)
	if err != nil {
		return err
	}
	defer func() {
		if e := root.Close(); e != nil {
			diagnose(e)
		}
	}()
	return filepath.WalkDir(dir, func(p string, e os.DirEntry, err error) error { // #nosec G703 -- requested source root
		if err != nil {
			return err
		}
		if e.IsDir() && dir != p && (skipDir(e.Name()) || file(filepath.Join(p, "go.mod"))) {
			return filepath.SkipDir
		}
		if !e.Type().IsRegular() || !strings.HasSuffix(p, ".go") {
			return nil
		}
		rel, err := filepath.Rel(dir, p)
		if err != nil {
			return err
		}
		data, err := root.ReadFile(rel)
		if err != nil {
			return err
		}
		fs := token.NewFileSet()
		f, err := parser.ParseFile(fs, rel, data, parser.ParseComments)
		if err != nil {
			return err
		}
		return visit(filepath.ToSlash(rel), f, fs, data)
	})
}
func unquote(s string) string {
	v, err := strconv.Unquote(s)
	if err != nil {
		return ""
	}
	return v
}

type finding struct {
	Path         string
	Line         int
	Kind, Detail string
	Generated    bool
}
type auditReport struct {
	Legacy   int
	Findings []finding
	Patches  []string
}

func audit(dir string, preview bool) (auditReport, error) {
	var result auditReport
	err := walk(dir, func(path string, f *ast.File, fs *token.FileSet, data []byte) error {
		generated := ast.IsGenerated(f)
		add := func(n ast.Node, kind, detail string) {
			result.Findings = append(result.Findings, finding{path, fs.PositionFor(n.Pos(), false).Line, kind, detail, generated})
		}
		var old *ast.ImportSpec
		alias := "json"
		eligible := !generated
		for _, imp := range f.Imports {
			name := unquote(imp.Path.Value)
			kind := ""
			switch name {
			case "encoding/json":
				old = imp
				kind = "legacy"
				if imp.Name != nil {
					alias = imp.Name.Name
				}
			case "encoding/json/v2", "encoding/json/jsontext":
				kind = "v2"
				eligible = false
			case "github.com/json-iterator/go", "github.com/goccy/go-json", "github.com/bytedance/sonic", "github.com/segmentio/encoding/json", "github.com/mailru/easyjson", "github.com/go-json-experiment/json":
				kind = "third-party"
			}
			if kind != "" {
				detail := name
				if imp.Name != nil {
					detail = imp.Name.Name + " " + detail
				}
				add(imp, kind, detail)
				if kind != "v2" && !generated {
					result.Legacy++
				}
			}
		}
		// Restrict previews to files where every reference to the import is a
		// simple Marshal or Unmarshal selector. This is a syntactic candidate only.
		selectors := map[*ast.Ident]bool{}
		ast.Inspect(f, func(n ast.Node) bool {
			switch x := n.(type) {
			case *ast.FuncDecl:
				if x.Recv != nil && slices.Contains([]string{"MarshalJSON", "UnmarshalJSON", "MarshalJSONTo", "UnmarshalJSONFrom"}, x.Name.Name) {
					add(x, "custom-method", x.Name.Name)
					eligible = false
				}
			case *ast.Field:
				if x.Tag != nil {
					tag, ok := reflect.StructTag(unquote(x.Tag.Value)).Lookup("json")
					if ok {
						for _, opt := range strings.Split(tag, ",")[1:] {
							if opt == "inline" || opt == "unknown" || strings.HasPrefix(opt, "format:") {
								add(x, "obsolete-option", opt)
								eligible = false
							}
							if opt == "omitempty" || opt == "string" {
								add(x, "wire-review", opt)
							}
						}
					}
				}
			case *ast.SelectorExpr:
				if id, ok := x.X.(*ast.Ident); ok && id.Name == alias && old != nil {
					selectors[id] = true
					if x.Sel.Name != "Marshal" && x.Sel.Name != "Unmarshal" {
						eligible = false
					}
					add(x, "selector", x.Sel.Name)
				}
			case *ast.Ident:
				if x.Name == alias && !selectors[x] && (old == nil || x != old.Name) {
					eligible = false
				}
			}
			return true
		})
		if preview && bytes.HasSuffix(data, []byte("\n")) && eligible && old != nil && len(selectors) > 0 && alias != "." && alias != "_" && !strings.ContainsAny(path, "\n\r\t") {
			pos := fs.PositionFor(old.Path.Pos(), false)
			lines := strings.Split(string(data), "\n")
			line := lines[pos.Line-1]
			start := pos.Column - 1
			changed := line[:start] + `"encoding/json/v2"` + line[start+len(old.Path.Value):]
			result.Patches = append(result.Patches, patch(path, lines, pos.Line-1, changed))
		}
		return nil
	})
	return result, err
}

func patch(path string, lines []string, at int, replacement string) string {
	first, last := max(0, at-3), min(len(lines), at+4)
	if lines[last-1] == "" && last == len(lines) {
		last--
	}
	var b []byte
	b = fmt.Appendf(b, "--- a/%s\n+++ b/%s\n@@ -%d,%d +%d,%d @@\n", path, path, first+1, last-first, first+1, last-first)
	for i := first; i < last; i++ {
		if i == at {
			b = fmt.Appendf(b, "-%s\n+%s\n", lines[i], replacement)
		} else {
			b = fmt.Appendf(b, " %s\n", lines[i])
		}
	}
	return string(b)
}

// Only accept an exact candidate from a fresh scan, never arbitrary patch input.
func applyReviewed(ctx context.Context, dir, name string, a auditReport) error {
	data, err := os.ReadFile(name) // #nosec G304 -- user-selected reviewed file
	if err != nil {
		return err
	}
	if len(a.Patches) == 0 || string(data) != strings.Join(a.Patches, "") {
		return errors.New("patch differs from current preview")
	}
	repo, err := output(ctx, dir, "git", "rev-parse", "--show-toplevel")
	if err != nil {
		return err
	}
	top := strings.TrimSuffix(string(repo), "\n")
	rel, err := filepath.Rel(top, dir)
	if err != nil || !filepath.IsLocal(rel) {
		return errors.New("module outside repository")
	}
	for _, args := range [][]string{{"apply", "--check"}, {"apply"}} {
		if rel != "." {
			args = append(args, "--directory="+filepath.ToSlash(rel))
		}
		args = append(args, "-")
		cmd := command(ctx, top, nil, "git", args...)
		cmd.Stdin = bytes.NewReader(data)
		if msg, err := cmd.CombinedOutput(); err != nil {
			return fmt.Errorf("git apply: %w: %s", err, msg)
		}
	}
	return nil
}
