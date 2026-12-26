# Test strategy and proof

Use contract cases with deterministic clocks and independent assertions.
t.Helper points failures to callers. Register cleanup immediately. On Go
1.24+ t.Context is canceled before cleanup. Join workers there and give
cleanup I/O its own finite budget. t.Chdir and t.Setenv affect the process,
so avoid parallel tests and parallel ancestors. Use t.TempDir for files.

## Test time and quiescence

Go 1.25+ supports testing/synctest. Test asynchronous state with a virtual
clock and a synchronization point. Real network I/O and external processes
belong in separately bounded integration tests.

```go
func TestDeadline(t *testing.T) {
    synctest.Test(t, func(t *testing.T) {
        ctx, cancel := context.WithTimeout(t.Context(), time.Second)
        defer cancel()
        time.Sleep(time.Second - time.Nanosecond)
        synctest.Wait()
        if ctx.Err() != nil {
            t.Fatal("early timeout")
        }
        time.Sleep(time.Nanosecond)
        synctest.Wait()
        if !errors.Is(ctx.Err(), context.DeadlineExceeded) {
            t.Fatal(ctx.Err())
        }
    })
}
```

- Use goleak.VerifyTestMain for package-wide ownership checks when supported.
  Per-test leak checks conflict with unrelated parallel tests. Fix lifetimes
  before considering narrow exclusions. Run -race under realistic contention.
- Use disposable service instances, explicit test DSNs and bounded contexts.
  Apply migrations from a clean database and a previous schema. Exercise
  rollback on PostgreSQL and file-backed SQLite. Use isolated Redis keys
  with expiry, verify replay safety and delete only those keys.
- Require fresh integration passes in integration jobs. Run -shuffle=on
  and save the seed, then replay with -shuffle=N -count=20. Preserve fuzz
  failures in testdata/fuzz. A seed pass differs from a timed campaign.
- For CLI golden tests compare stdout, stderr and exit code independently.
  For JSON compare both semantic content and contractual framing. Make
  golden updates explicit and inspect the diff.
- Use -coverprofile and go tool cover -func for package data. Intersect
  covered source ranges with changed lines for review. Distinguish
  uninstrumented packages and generated files from uncovered branches.
