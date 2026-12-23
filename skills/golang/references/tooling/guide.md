# Running the Go skill tools

Set GO_SKILL to the absolute skill directory. Run from a trusted checkout.
The Bash launcher compiles a temporary native CLI with the Go build cache,
no external modules and Go 1.27+ for JSON v2. Set GO_SKILL_GO to an absolute
host go binary when PATH points at an older project compiler. Child commands
use the original environment. Native alternative for Windows or repeated use:

```bash
GOWORK=off go build -C "$GO_SKILL/scripts/tool" -o "$HOME/bin/go-skill" .
```

Use a command followed by flags, then the directory. --help lists options.
Output is JSON. --json makes it compact. Exit 0 means requested gates
succeeded, 1 indicates a failed gate, 2 indicates a CLI or execution error.
--timeout limits the command budget. Use repository CI isolation for hard
process limits. Test output and paths can contain sensitive data.

## Scope

A root go.work selects its use entries, including external paths. At a
module root the default is that module. --workspace searches the enclosing
workspace or discovers nested go.mod files when no workspace is active.
Review module paths before running code. Set matching GOFLAGS for tags.
Use --standalone for an additional GOWORK=off test. Workspaces can mask
missing dependencies. Inspect each independently released module in CI.

- inspect lists compiler, platform, CGO, module requirements, package names,
  local imports, generated markers, build constraints, tools on PATH and
  configuration paths. Go list sees active packages. AST inventory includes
  inactive files and tests. Inspect go:build expressions and deployment
  settings before claiming coverage. Inspecting a project may populate Go
  caches. It does not run generators.
- json-audit lists imports and selectors, custom methods and risky tag
  options. --fail-legacy fails on owned legacy and known third-party imports.
  --preview returns candidate unified diffs. --apply-reviewed requires a
  matching reviewed diff in a single Git module. See [migration](../json/migration.md).
- test runs go test -json ./... per module. Flags include --race, --cover,
  --shuffle, --count 5, --fresh, --integration Integration and
  --require-integration. The last flag disables caching and requires at
  least one matching pass with no matching skips in each selected module.
  Integration classification is a case-sensitive substring of full test names.
  Counts include parent tests, subtests and repeats. The summary aggregates
  primary runs only, excluding standalone and extra compiler reruns. Read cached, empty,
  skipped and failed packages separately. SkipDetails records the last
  non-header output line for each skip when present. Coverage is per package.
- lint runs golangci-lint run ./... per module. The existing shell wrappers
  select lint or test --race --cover. Check config verify separately.
- verify combines test, go vet, formatting of owned sources, go mod verify,
  JSON inventory and installed lint. --minimum-toolchain go1.23.12 requests
  an additional exact standalone compiler run. It may fetch the compiler.
  --vuln invokes installed govulncheck and may access a vulnerability DB.
  --generate copies the module, executes go generate with GOWORK=off, and
  checks changes with Git. Use only on trusted, self-contained modules.
  A copy is not a sandbox. Generators can access external paths, secrets
  and networks. Check linked worktrees, symlinks and external inputs first.
  Run other project-specific generation and tidy checks separately.
- benchmark --baseline before.txt --candidate after.txt compares Go benchmark
  samples by package, name and unit. Review missing sides (N=0). A zero
  baseline has no percent delta. If installed, benchstat adds its analysis.

## Direct checks

For hosts without the CLI use go work edit -json to enumerate modules.
Run relevant commands in each, respecting platform and project conventions.

```bash
go list ./...
gofmt -l .
go vet ./...
go test -json -count=1 ./...
go test -race -cover ./...
go mod verify
golangci-lint config verify
golangci-lint run ./...
```

Check exit status, package coverage, individual skips, build failures and
no-test packages. Report missing tools. Avoid implying skipped checks passed.
