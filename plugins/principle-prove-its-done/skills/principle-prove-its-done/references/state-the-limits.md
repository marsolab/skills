# State the Limits

Choose a status per requested outcome. Identify the environment, evidence
and any missing check. Keep the report proportional to the task.

- **Verified** — direct evidence meets all required conditions.
- **Partial** — only part is verified. Name the unresolved conditions.
- **Blocked** — a concrete dependency prevents a check. State what unlocks it.
- **Failed** — an observed result violates a condition. Show expected and actual.
- **Not checked** — no check was run. Give the reason when relevant.

**Avoid.** Combine a known production failure and a successful local test
into a general claim of partial success without disclosing the failure.

**Prefer.** Report the production failure first. Record the local pass
separately. If a missing permission blocks another check, identify that
permission and what remains unknown.

## Check

A failed required condition stays visible until a new check resolves it.
A stale result cannot verify changed inputs. Omit unnecessary status labels
for a single obvious result.
