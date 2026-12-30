# Find the Root Cause examples

## Memory pressure

**Avoid.** Double the memory limit and close the incident.

**Prefer.** Compare retained bytes after equal batches at fixed concurrency.
If live objects grow, inspect which references keep them alive. If only peak
usage follows concurrency, test a smaller batch. A temporary limit increase
needs a review point. Verify the fix under the original limit.

## Flaky checkout

**Avoid.** Replay a real payment or declare success after one green retry.

**Prefer.** Replay sanitized events against a fake gateway. Fix the clock
and vary callback order. If only reversed delivery loses the receipt, trace
the state transition and test both orders. Without a trace, report the gap.

## Interacting causes

**Avoid.** Keep increasing timeouts after the prediction fails.

**Prefer.** Replay the last working and failing cases with the same fixture.
Test parallelism and cache state separately, then together. If only warm
parallel runs fail, report the interaction and the open mechanism.
