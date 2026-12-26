# Defensive Go review

Identify untrusted inputs, sensitive outputs and resource budgets. Test
boundary behavior with synthetic data. Keep logs, test failures, profiles
and traces free of credentials and request bodies.

- Bind SQL values. Allowlist dynamic identifiers, MIME types, URL schemes
  and destinations. Recheck redirects against the same destination policy.
  Bound request and decoded response bytes, fan-out, work duration and
  retry attempts. Test malformed, oversized and canceled requests.
- Verify server identity and the intended CA roots. Preserve safe TLS
  defaults and the project's minimum version. Use deployment secret stores,
  scoped access and rotation. Test with a local TLS server and test roots.
- For file access use a trusted directory and constrain operations to it.
  On Go 1.24+ consider os.OpenRoot. Lexical checks alone cannot constrain
  symlink traversal. Validate archive members and enforce expanded size
  budgets. Prefer private temporary directories and atomic publication.
- Check go.mod, go.sum, replacements, vendoring and tool dependencies.
  go mod verify checks downloaded module contents. Run govulncheck ./...
  on the actual build configuration and distinguish reachable findings
  from dependency inventory. Update the smallest compatible dependency
  set, rerun tests and recheck findings. Protect private module paths.
- Treat go generate, test binaries and custom build commands as executable
  project code. Use disposable CI environments without production credentials
  for untrusted changes. Keep new regression tests alongside the fix.

See [Go security practices](https://go.dev/doc/security/best-practices).
