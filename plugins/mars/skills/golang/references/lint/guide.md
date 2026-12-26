# Lint and hooks

Keep the repository's configuration. Run gofmt on changed owned files,
goimports where used, go vet and the pinned linter on affected modules.
Review automatic fixes separately. Explain narrow suppressions with a
specific linter name and the reason a finding cannot apply.

For new modules the [standard profile](../../assets/lint/standard.yml)
checks correctness, resource handling, context and security. The
[strict profile](../../assets/lint/strict.yml) adds exhaustive, gocognit,
funlen, wrapcheck, mnd, revive and wsl_v5. Both target golangci-lint
2.16.0. Use a linter built with a compiler supporting the target Go version.

```bash
"$GO_SKILL/scripts/lint/setup_golangci_lint.sh" . --profile=standard
golangci-lint config verify --config .golangci.yml
"$GO_SKILL/scripts/lint/run_lint.sh" --workspace
```

The [installer](../../scripts/lint/setup_golangci_lint.sh) does not install
tools. It checks local YAML, TOML and JSON files. Inspect inherited
configuration with golangci-lint config path first. --force only replaces
a regular .golangci.yml. Resolve alternate formats explicitly. Validation
runs during setup when the binary is installed. Recheck in CI.

--hook opts into one module-specific pre-commit hook and --force-hook
allows replacement. Check core.hooksPath and linked worktrees before use.
A shared hook affects other checkouts. The hook enters the module relative
to the worktree root and checks the working tree, including unstaged edits.
Use a repository-owned dispatcher for multiple modules.
