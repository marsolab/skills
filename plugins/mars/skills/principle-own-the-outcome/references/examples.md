# Own the Outcome examples

## Release to a registry

**Avoid.** Announce publication when the pull request passes.

**Prefer.** For an authorized release, follow the merged revision through
CI. Check the published tag and compare the downloaded artifact with that
revision. If publishing credentials are unavailable, finish local checks
and identify the specific permission still needed.

## Interrupted export

**Avoid.** Submit a second paid export because the browser timed out.

**Prefer.** Look up the original job ID. If complete, verify the output.
If pending, follow that job. If its state cannot be determined, report
the uncertainty and avoid a duplicate charge.

## Cancellation during a retry

**Avoid.** Keep submitting jobs after a stop request.

**Prefer.** Stop new attempts. Check whether cancellation of the existing job
is safe and authorized. Report effects that might still complete.
