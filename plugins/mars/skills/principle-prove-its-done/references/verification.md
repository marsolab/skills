# Prove It Works

Choose an observation that would fail if the user's problem returned.
Record the input, command or action, and expected result. Keep fixtures
small enough to repeat. Exercise the same path before and after the fix.

## Example

A CSV export loses its last row when the final batch is incomplete.

- **Avoid.** Accept a successful build or an exit code as proof of row count.
- **Prefer.** Export 101 distinct records with a batch size of 100. Parse
  the output with an independent reader. Compare every ID and its order
  with the input. Check for duplicates as well as omissions.

## Check

Repeat with empty input, an exact batch, and multiple batches. Add a
regression test for the original failure. Confirm the test can detect a
missing row. Check that the artifact belongs to this run. If production
verification is unavailable, report the tested environment and the gap.
