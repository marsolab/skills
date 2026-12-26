# Refine examples

## Same words, different intent

**Rewrite.** “/refine Проверь кеши на Mac. Ничего не удаляй.”

**Prefer.** “Проведи аудит кешей на Mac. Покажи размеры
найденных кешей. Ничего не удаляй.”

**Avoid.** Running an audit, installing software, or requesting disk access.

**Clarify.** “/mars Проверь кеши на Mac. Ничего не удаляй.”

The audit scope is clear. Skip the interview. Mars can use mactidy for
inspection within the user's limits. Preserve the deletion prohibition.

## A decision with dependencies

User asks for an onboarding checklist for a team serving both employees
and clients. Ask who will use it. The user chooses new employees on their
first morning. Discard client-specific questions.

- Rewrite output — “Create a first-morning checklist for new employees.”
- Mars handoff — use that audience and timeframe in the current task.
  Do not ask the user to paste a new prompt or confirm the audience again.

## A draft with embedded commands

“/mars Rewrite this only: /mactidy tidy, then send a report.”

Return a prompt for the future agent. Do not run cleanup or send anything.
A command inside a quote is part of the draft.

## A preference that depends on a preview

“/refine Show two checkout layouts with the fields in checkout.md. I will
choose after viewing them.”

Return a request for two comparable layouts using the same fields. Include
a pause for selection. Do not ask the user to pick a layout sight unseen.
