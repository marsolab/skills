# Measure and explain performance

Choose a representative workload and a correctness oracle. Record data
shape, toolchain, build flags, architecture, CPU quota, GOMAXPROCS, memory
limit and concurrency. Compare baseline and candidate using identical
inputs and controlled cache state. Alternate runs to detect drift.

```bash
go test -run '^$' -bench . -benchmem -count=10 ./... > before.txt
# Repeat in the candidate checkout and save as after.txt.
"$GO_SKILL/scripts/go-skill" benchmark --baseline before.txt --candidate after.txt
```

Use benchstat with enough independent samples. Compare ns/op, B/op,
allocs/op and throughput together. Preserve units and separate missing
benchmarks. A median delta alone cannot establish significance. For service
load include queue time, errors, dropped requests and p50/p95/p99 from
raw or histogram observations. Keep arrival rate and warm-up constant.

## Diagnose a bottleneck

- Collect a CPU profile for a representative interval. Compare flat and
  cumulative costs. For memory compare alloc_space churn to inuse_space
  retention. Inspect backing arrays, unbounded caches and goroutine stacks.
- Use go build -gcflags='-m=2' on the affected package to locate escaping
  values. Confirm their cost in profiles. Recheck lifetimes before pooling,
  and clear sensitive or oversized objects. Track heap growth and GC CPU.
- For low CPU and high latency inspect execution traces and sampled block
  and mutex profiles separately. Profiling changes timings. Limit collection
  duration, protect artifacts and restore sampling settings.
- Compare actual GOMAXPROCS and CPU throttling inside the deployment cgroup.
  Container defaults depend on runtime and module version. GOMEMLIMIT is a
  soft runtime budget. Reserve headroom for CGO, mappings and other processes.
  GOGC trades memory for collection frequency. Avoid tuning through leaks.
- For PGO compare -pgo=off and a representative CPU profile with the same
  compiler and workload. Validate binary size, cold paths and production
  latency after rollout. Refresh profiles when workloads change.

For commands see [development](../development/guide.md) and
[benchmark loops](../testing/perf-and-parallel.md).
