# Mars examples

## A new request

**Avoid.** Start editing after the user asks to speed up export.

**Prefer.** Read the export path. Ask about the target workload if missing.
Compare options and include the benchmark in one approval request.

## An interrupted task

**Avoid.** Request approval again for an unchanged fix.

**Prefer.** Check the current diff and prior approval. Resume the missing
checks. If a schema migration becomes necessary, explain the added risk
and ask about the revised plan before changing the schema.

## A Go service with a busy database

**Avoid.** Assume that a lock error requires a longer timeout.

**Prefer.** Use Go guidance to inspect connection pooling and transaction
lifetimes. Use SQLite guidance to check journal mode and writer contention.
Propose one change and verify it under the original concurrent workload.

## A draft that mentions cleanup

**Avoid.** Inspect a Mac or delete caches when asked to rewrite a prompt.

**Prefer.** Use refine to preserve the draft's constraints. Return the
revised text. A later request to inspect the Mac activates mactidy.

## An unresolved design question

**Avoid.** Delegate the whole implementation or silently change models.

**Prefer.** Identify the evidence and remaining uncertainty. When permitted,
ask advisor about that decision. Test the recommendation against the facts.

## A retried import

**Avoid.** Treat a green build as proof that retries are safe.

**Prefer.** Use Prove It's Done to define one record per source ID.
Check the import boundary, enforce uniqueness in storage, and interrupt
a test import. Resume and compare stored records with a single successful import.

## A change of scope during clarification

**Avoid.** Ask about migration credentials after the user chose a
feasibility report, or treat that answer as approval to migrate.

**Prefer.** Use Refine in Clarify mode to retain the report scope and
exclusions. Continue the analysis in Mars. If the user instead asks for
a prompt to request that report, use Rewrite and stop after the prompt.

## A decision after a second opinion

A reviewer recommends replacing SQLite. The user authorized a query fix
only. Check the claimed bottleneck with Go and SQLite evidence. Keep a
database replacement outside the current change. If it is necessary,
explain why and seek a revised plan. The advisor cannot approve that change.

## An interrupted migration

**Avoid.** Restore an old snapshot over live writes, then mark the incident
resolved because the job restarted.

**Prefer.** Select SQLite. Use Make It Reversible to protect later writes
and establish a safe copy. Use Find the Root Cause to isolate where rows
disappeared. Use Own the Outcome to track the approved recovery job.
Prove It's Done compares restored records and later writes with the baseline.
If restoration fails in isolation, stop the live change and report the gap.

## A local typo

**Avoid.** Start an investigation, create a backup procedure and ask whether
to publish the correction.

**Prefer.** For a direct request to fix a unique spelling error in a
local draft, say “I’ll correct the heading and check the diff.” Make the
edit and verify the diff. No further approval or specialist is needed.

## A one-line change grows

**Avoid.** Stay in Quick because the diff is short.

**Prefer.** A draft correction can proceed in Quick. If the word is a public
field name, pause for a Standard compatibility plan. If the edit immediately
changes production routing, use Critical and confirm impact and recovery.
