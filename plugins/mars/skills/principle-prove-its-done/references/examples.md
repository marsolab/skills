# Prove It's Done examples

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

## One change across several guides

A service accepts a job ID and a customer ID. Clients can retry the request.
Only the owning customer can start the job. A job can run once.

**Avoid.** Start a worker before checking ownership. Treat a successful
HTTP response as evidence that the worker ran exactly once.

**Prefer.** Parse distinct IDs at the boundary. Check ownership. Define
the transition from pending to running and claim it atomically. In a test
environment, send duplicate requests and interrupt a worker. Inspect job
state and the recorded effects. If reporting a speedup, run the same mix
of retries and compare completed jobs, errors, and latency.

## Incomplete release

**Avoid.** Call a release verified because local tests pass.

**Prefer.** Confirm the regression test fails for the original defect. Check
the deployed revision and report a missing remote permission as a blocker for
that check. Keep local evidence separate.
