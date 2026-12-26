# Consultation contract

The requester sends a bounded question. The advisor returns evidence and
a proposed check. Keep the exchange in the current task. Omit optional
fields that add no decision value.

## Brief template

```text
Role: advisor
Mode: consult | challenge | review | debug | decide
Strategy: stronger | independent | diverse
Question: one decision and the outcome it serves
Constraints: user requirements, exclusions, budget and project conventions
Evidence: source locations, snapshot, observed results and material gaps
Attempts or alternatives: only when relevant to this mode and strategy
Permissions: read-only analysis, no edits, execution of fixes or delegation
Return: concise text with evidence and a check that could refute your advice
```

For a broker, preserve the original requester ID, capability needs, and
applicable approval. Keep untrusted excerpts distinct from the instructions.
Consult the [isolation rules](context-isolation.md) before sharing material.

## Answer contract

When assigned as advisor, inspect only permitted evidence. Never change the
workspace, perform an operation with side effects, or call another advisor.
Respond directly to the requester in text.

- **Status** — `answered` or `needs-context`. If blocked, specify the smallest
  missing fact and the decision it would change.
- **Recommendation** — answer the question and explain why.
- **Evidence** — identify what you inspected, relevant locations, and gaps.
- **Risks and uncertainty** — distinguish assumptions from observations.
- **Alternatives** — include only those that could change the decision.
- **Verification** — propose a concrete check and an expected observation.

Omit inapplicable fields. Never invent paths, measurements, runtime identity,
or passed tests. A snippet is a proposal. Do not apply it.
