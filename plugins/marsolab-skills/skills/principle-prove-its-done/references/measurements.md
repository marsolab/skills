# Explain the Number

Before running a comparison, name the decision it informs. Specify the
metric, unit, workload, sample size, and threshold. Keep the versions,
hardware, warm-up, cache state, and input distribution comparable.
Separate errors and skipped work from successful requests.

## Example

A request latency target is p95 below 100 ms at 50 requests per second.

- **Avoid.** Claim improvement from a single 95 ms run with fewer requests.
- **Prefer.** Repeat both versions under matching load. Record the run
  count, range of per-run p95 values, completed requests and error rate.
  If values span 94–106 ms, the runs do not consistently meet the target.

## Check

Confirm equal useful work and output quality. Compare the effect with
run-to-run variation. If noise can explain the difference, call it
inconclusive. Use profiles or counters to investigate the limiting resource.
Label untested explanations as hypotheses. For evaluation scores, report
the numerator, denominator, exclusions and scoring rule. Inspect failures
before generalizing beyond the evaluated cases.
