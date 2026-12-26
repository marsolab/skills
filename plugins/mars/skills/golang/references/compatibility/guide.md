# Compiler, language and runtime

Compare go version, go env GOMOD GOWORK GOEXPERIMENT GOTOOLCHAIN, module
directives, build constraints and CI. The compiler running the command may
have switched automatically. A newer compiler with an older go directive
can still expose newer standard-library APIs. Run the oldest supported
toolchain on its own with GOTOOLCHAIN=local, and exercise release build tags.
Use GOWORK=off to check independently shipped modules.

| Floor | Available decisions |
|---|---|
| 1.18 | generics, fuzz tests, workspaces |
| 1.20 | errors.Join and context.WithCancelCause |
| 1.21 | slog, slices, maps, cmp, min/max, OnceValue(s), context.AfterFunc and WithoutCancel |
| 1.22 | integer range, fresh loop declarations, ServeMux method and path patterns |
| 1.23 | iter.Seq, range over functions, new timer channel semantics |
| 1.24 | testing.B.Loop, T.Context, T.Chdir, os.Root, tool directives |
| 1.25 | sync.WaitGroup.Go, stable testing/synctest, experimental JSON v2 |
| 1.26 | errors.AsType, new(expression), updated go fix |
| 1.27 | standard encoding/json/v2 and encoding/json/jsontext |

Check language versions for loop capture including predeclared variables.
Check main module and GODEBUG overrides before relying on timer behavior.
Keep older patterns for consumers below the floor. Do not raise go.mod or
silently enable experiments to make a test pass. For optional modern paths
pair build constraints with compatible tests. See [toolchains](https://go.dev/doc/toolchain)
and the [release history](https://go.dev/doc/devel/release).
