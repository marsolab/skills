# Test the Failure

Choose a fixture that reaches the original failure. Keep the environment,
input and assertion fixed. Run against the broken revision in isolation.
Confirm the failure is the intended one before testing the fix. If the
old state is unavailable, use a safe negative control and report the gap.

**Avoid.** Count a missing dependency or a compilation error as evidence
that the test catches an omitted record.

**Prefer.** Reproduce the missing last row on a partial batch. Confirm the
assertion identifies the missing ID. Repeat after the fix and verify an
exact batch still passes.

## Check

Record the failing assertion, the successful run and a neighboring control.
Never reintroduce a dangerous defect in a live system to obtain evidence.
