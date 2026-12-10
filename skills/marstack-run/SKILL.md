---
name: marstack-run
description: >-
  Use the Marstack engineering workflow when asked to diagnose a reported
  regression, fix it, or carry a bug report through verification.
metadata:
  version: "0.1.0"
---

# Marstack

Start with the user's example. Identify what they did, what they expected,
and what they observed. If the report leaves one of these unclear, inspect the
available example or existing contract first.

Choose the requested stopping point.

- For an explanation or a plan, use read-only evidence and describe the first
  check that would distinguish the likely causes. Finish at the requested
  deliverable.
- For a fix, follow the [bug-fix workflow](references/bug-fix.md) through its
  acceptance check.
- For verification of an existing change, use the installed
  `marstack-verify` skill. When running standalone, exercise the reported
  action through its normal entry point and compare the observed result with
  the user's expectation.

Work directly on a bounded task. When the assignment calls for independent
workers, use `rally` if available and permitted by the host. Give each worker
an observable result to return. Keep responsibility for the final check in the
invoking session. Honor requests for solo work and the user's stopping point.
