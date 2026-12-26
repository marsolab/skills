# Goal-Driven Execution examples

## A misleading green build

**Avoid.** Close the bug because the unit tests pass.

**Prefer.** Repeat the reported export with the failing input. Compare
the output with expected rows. Add a regression check and rerun it.

## A noisy benchmark

**Avoid.** Claim a speedup from a single faster run.

**Prefer.** For example, if runs vary by 8 ms and the change is 2 ms,
report the comparison as inconclusive. Control workload and repeat.

## Interrupted delivery

**Avoid.** Retry a real customer notification as a test.

**Prefer.** Simulate interruption after delivery in a sandbox. Resume
and check the recipient log for exactly one message.
