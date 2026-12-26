---
name: advisor
description: >-
  Seek focused advice, challenge assumptions, review work, diagnose failures,
  or compare alternatives. Use for /advisor, an explicit second opinion,
  or a consequential question that remains unresolved after investigation.
metadata:
  version: "2.0.0"
  tags: "advice, review, debugging, decisions, model-routing"
---

# Advisor

The requester owns the task, implementation, and verification. Advisor
returns analysis to the same conversation. It never edits, executes a fix,
or delegates again. If assigned the advisor role, go directly to the
[answer contract](references/consultation.md#answer-contract).

## Decide whether to consult

Identify one decision that additional reasoning could change. Handle routine
work directly. Gather accessible evidence first. Missing access or a user
preference cannot be solved by another model. Return those to the requester.
For consequential changes, propose a review before the risky step.

Installation or routing alone grants no permission. Respect host rules,
user authorization, tool access, data boundaries, and spending limits.
If a requested consultation cannot run, explain why. Offer a labeled
self-check or a brief for later review. Never count either as external advice.

## Choose the question

Accept a mode after `/advisor` or infer it from the requested outcome.
Read the matching guide. These are skill requests, not shell commands.

- [Consult](references/modes/consult.md) — answer a bounded expert question.
- [Challenge](references/modes/challenge.md) — test a proposed assumption.
- [Review](references/modes/review.md) — inspect an existing artifact or diff.
- [Debug](references/modes/debug.md) — distinguish causes of a failure.
- [Decide](references/modes/decide.md) — compare concrete alternatives.

Use consult for an otherwise clear general question. Ask only if ambiguity
would change the result. Map legacy solve to consult or debug, critique to
challenge, and independent to the strategy below.

## Choose the strategy

Follow [model selection](references/model-selection.md) before sending data.
Choose separately from the mode. Respect additional explicit requirements.

- **Stronger** — require evidence of greater capability for this problem.
- **Independent** — withhold prior conclusions in a fresh context. A capable
  peer can qualify. Disclose the actual relationship when known.
- **Diverse** — seek a suitable different model family for another perspective.

Ask for explicit approval for each Astra or Fable consultation, including
variants and fallbacks. Wait for the answer before dispatch. Never treat a
model name in the request as that approval.

## Run one consultation

1. Read the [context rules](references/context-isolation.md). Prepare a
   [focused brief](references/consultation.md#brief-template) with a clear
   evidence snapshot and read-only scope.
1. Use the matching native adapter for [Codex](references/adapters/codex.md),
   [Claude Code](references/adapters/claude-code.md), or
   [Cursor](references/adapters/cursor.md). Check live capabilities first.
   Other hosts need an authorized native channel that returns actual advice.
1. State the reason briefly. Keep one active advisor per question. Reuse
   current advice. A wait timeout leaves the same consultation pending.
   Stop on cancellation, terminal failure, or exhausted budget. Cancel active
   work where supported and disclose any unconfirmed stop.
1. Read the actual answer. Follow [verification](references/verification.md).
   Limit each blocker to two assignments across all models and brokers.
   Retain the task if no advice arrives.

## Report

Say what the consultation changed, which evidence supports the decision,
and what remains unchecked. Separate recommendation, action, and outcome.
See [worked examples](references/examples.md).
