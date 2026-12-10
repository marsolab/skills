---
name: marstack-verify
description: >-
  Verify a behavioral claim about a software change through its consumer or
  user entry point. Use when asked to confirm a fix, check an existing change,
  or establish what a local test or CI run actually proves.
metadata:
  version: "0.1.0"
---

# Verify a change

Translate the claim into an observation a consumer can make. Pick the exact
revision or artifact, the normal entry point, a representative input and the
expected output or effect. Use the target environment when it is available
within the user's scope.

1. Choose a check that distinguishes success from the old behavior. For a
   regression, reuse the original input and any baseline already captured.
   If reproducing the old version would disturb active work, use an isolated
   checkout or state explicitly which comparison is missing.
2. Exercise the entry point. Observe the output, persisted state, or action
   visible to its consumer. For example, to verify an exported file, open the
   file and inspect the relevant records. If an adjacent input could expose an
   overly broad fix, check it once.
3. Compare the observation with the expected result. A mismatch is a finding.
   When asked only to verify, preserve the implementation and report the
   smallest reproducible case.

Give the verdict, the target you checked, and enough of the command or user
action and actual result for someone else to repeat it. Use **confirmed**,
**contradicted**, or **unverified** per claim. For example, a local plugin
install can confirm local discovery while a requested workspace installation
remains unverified. Name the missing observation and its prerequisite.
