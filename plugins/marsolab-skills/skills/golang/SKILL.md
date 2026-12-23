---
name: golang
description: >-
  Build, review, debug and test Go applications, services, CLI tools and
  libraries. Use for Go modules and workspaces, gopls refactors, JSON v2,
  HTTP, SQL, concurrency, logging, tests, benchmarks, profiling and lint.
  Includes Go tools for inspection, migration previews and verification.
metadata:
  version: "1.5.0"
  tags: "go, golang, backend, cli, concurrency, sql, testing, tooling, json, gopls"
---

# Golang

## Start with the repository

Read project instructions, affected packages, go.mod, any go.work and CI.
Identify the supported compiler range, target platforms, generated files,
public contracts and established tools. Preserve the existing stack and
minimum Go version unless the task requires changing them. Use the
[compatibility guide](references/compatibility/guide.md) for version gates.

For symbol changes use [gopls](references/development/guide.md#semantic-navigation-and-refactoring).
Resolve declarations, references, implementations and callers before editing.
Preview semantic renames and code actions. Check diagnostics and diff after
edits. Avoid global text replacement. Check other build tags, generated
sources and external contracts separately. Keep read-only reviews read-only.

## Topic guides

Read the relevant guides on demand. Combine them for cross-cutting changes.

| Task | Guide |
|---|---|
| Modules, tooling, semantic navigation, releases | [Development](references/development/guide.md) |
| Components, ownership, compatibility, application lifecycle | [Architecture](references/architecture/guide.md) |
| Naming, packages, generics, iterators, pitfalls | [Style](references/style/guide.md) and [index](references/style/idioms.md) |
| Codec migration, jsontext, custom methods, wire fixtures | [JSON v2](references/json/guide.md) |
| Wrapping, matching, cleanup and rollback | [Errors](references/errors/guide.md) |
| Workers, conc, errgroup, channels, cancellation | [Concurrency](references/concurrency/guide.md) |
| TestDeep, integration, fuzzing, race and synctest | [Testing](references/testing/guide.md) |
| ServeMux, Chi, streams, HTTP clients and shutdown | [HTTP](references/http/guide.md) |
| PostgreSQL, SQLite, sqlc, goose, pools and retries | [SQL](references/sql/guide.md) |
| CLI flags, help, output and exit codes | [CLI](references/cli/guide.md) |
| Typed slog, handlers and redaction | [Logging](references/logging/guide.md) |
| Metrics, tracing and operational signals | [Observability](references/observability/guide.md) |
| Profiling, benchmarks, allocation and CPU budgets | [Performance](references/performance/guide.md) |
| Input, credentials, paths, dependencies and TLS | [Security](references/security/guide.md) |
| Formatting, profiles, hooks and suppressions | [Lint](references/lint/guide.md) |
| Hangs, contention, leaks, flakes and regressions | [Troubleshooting](references/troubleshooting/guide.md) |
| CLI arguments, reports and coverage limits | [Skill tools](references/tooling/guide.md) |

## Engineering decisions

- Define small interfaces at the consumer. Inject dependencies and keep
  domain behavior independent of adapters. For new services consider
  net/http or Chi, sqlc with goose, and structured slog.
- Use encoding/json/v2 for new and existing project-owned JSON operations.
  For migration include aliases, wrappers, tests and project-owned generators.
  Regenerate outputs. Leave dependency internals and vendor alone. Preserve
  wire behavior with fixtures and rescan. In reviews report remaining direct
  calls. Keep unrelated changes scoped and report any blocked migration.
  Go 1.25–1.26 require GOEXPERIMENT=jsonv2. Go 1.27 includes v2 by default.
- Give every goroutine an owner, termination path and join. Bound fan-out
  by downstream capacity. For structured pools and ordered callbacks
  consider [sourcegraph/conc](references/concurrency/conc.md). Use context
  through blocking work. Close channels after all senders have stopped.
- Handle errors once. Wrap for errors.Is/As where callers need matching.
  Preserve operation and cleanup failures, including Close, Flush and
  rollback errors. Avoid secrets in responses, diagnostics and logs.
- Prefer [go-testdeep](references/testing/testdeep.md) for new assertions
  and HTTP tests where dependencies are welcome. Preserve existing stacks.
  Use standard testing for dependency-free projects. Exercise failure
  paths and cancellation. Use real services for integration claims.

## Run and verify

Follow the repository's own commands first. The optional [Go CLI](scripts/go-skill)
needs a Go 1.27+ host to build. Run from the target project with the absolute
path to the installed script. Its child commands use the project's Go environment.
For older hosts use the [direct checks](references/tooling/guide.md).

```bash
"$GO_SKILL/scripts/go-skill" inspect --json .
"$GO_SKILL/scripts/go-skill" json-audit --preview .
"$GO_SKILL/scripts/go-skill" test --workspace --race --cover --shuffle .
"$GO_SKILL/scripts/go-skill" verify --fresh .
"$GO_SKILL/scripts/go-skill" benchmark --baseline before.txt --candidate after.txt
```

Run checks appropriate to the change. Distinguish compilation, package
tests, fresh integration passes, cached results, skipped checks and deployment
evidence. Race runs cover exercised paths. Measure before optimizing.
Report commands, scope, failures, untested platforms and remaining risks.
Tool installation, hooks, dependency changes and generation are opt-in.
