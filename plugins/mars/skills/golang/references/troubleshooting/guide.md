# Troubleshooting

Capture the exact failing command, first relevant error, build tags, module,
toolchain and reproducible input. Reduce scope while keeping the failure.
Avoid logging secret values. Verify the original reproduction after repair.

| Symptom | First evidence | Experiment |
|---|---|---|
| Works locally, fails CI | go env GOMOD GOWORK GOEXPERIMENT, compiler and tags | run standalone with the CI compiler |
| Missing packages | go work edit -json and go list ./... in each module | compare workspace vs GOWORK=off |
| gopls misses symbols | build errors, active file set and workspace roots | query declaration and implementation on saved files |
| Hung test | bounded -timeout, goroutine dump | identify owner of each blocked channel, lock or timer |
| DB requests stall | pool wait deltas and open rows | ensure transaction calls use tx and release rows |
| Rising goroutines | two profiles under steady traffic | cancel workload, join workers and compare stacks |
| Memory grows | live heap vs cumulative allocations, RSS | compare after quiescence and inspect retention |
| p99 spikes | queue age, contention, GC, throttling | trace a short interval at the same load |
| Flaky test | shuffle seed and first failure | isolate package, repeat with -count and run -race |
| Green build with missing integration | JSON skip events, tags and cache | run fresh with required service fixtures |

For hangs, draw wait dependencies and locate cycles including nested work
submitted to a full pool. A timeout bounds the reproduction. Confirm leaks
are gone after cancellation and failures without relying on arbitrary sleeps.
