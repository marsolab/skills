# Model selection

## Check eligibility before dispatch

1. Check the host's actual delegation rules and the user's authority for
   this task. Do not infer permission to select a different model, expose
   private data, or spend money from a skill being loaded.
1. Inspect available profiles, model identifiers, effort settings, costs,
   context behavior, permissions, and result delivery. Use the host's
   descriptions for this task. Names and version numbers alone prove little.
1. Filter by the user's required model, effort, provider, data restrictions,
   and budget. Preserve all hard constraints. If a required option is
   unavailable, report it. Substitute only within authorized alternatives.
1. Choose a strategy. Respect any additional requirements, such as a
   stronger model that must also work in isolation.

## Choose among eligible candidates

- **Stronger** for a difficult blocker or an explicit upgrade request.
  Require a supported selection and evidence of a relevant advantage.
  Higher effort on the same model is not an upgrade. If the requester is
  already the strongest, say so. If its identity is unknown, a best available
  expert may advise when the user permits that uncertainty. Disclose that
  superiority is unverified. Never claim a verified upgrade in that case.
- **Independent** for a fresh second opinion. A peer is sufficient if it
  can work from the primary evidence without the first answer. If isolation
  fails, ask before substituting critique for a required independent review.
- **Diverse** when a different family may reveal a blind spot. Confirm both
  families from trusted metadata. A different identifier alone is insufficient.
  Diversity does not imply greater ability or independent context.

Default to independent for an unqualified second opinion. For a labeled
proposal, an independent challenge may see the proposal but must not see the
requester's verdict. For an independent solution, omit the proposal too.

Prefer the least costly suitable option when costs are comparable and known.
Do not invent prices. If a hard budget cannot be checked, do not dispatch
until resolved. Include expected context size, time, and further calls when
assessing cost. Avoid parallel fan-out. Keep the main session model unchanged.

## Approval and identity

Before every Astra or Fable assignment, including variants, named requests,
fallbacks, and a second attempt, ask for the specific model and question.
Wait for explicit consent. A broker can reuse a confirmed approval for
that exact pending consultation once. A prior assignment cannot authorize
another. Respect refusals. Keep working on independent steps while waiting.

Record requested model and effort, accepted settings, advisor ID, strategy,
and effective model or effort if confirmed by the host. Mark unknown values
as unknown. A model's self-description cannot verify the backend. If the
runtime substitutes a model, disclose it and check eligibility again.
