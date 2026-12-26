# Codex

Check the available native subagent schema and permissions for this session.
Follow [model selection](../model-selection.md). A skill or interface file
does not authorize model overrides.

## Dispatch

- When the collaboration tools are exposed, inspect the permitted models
  and efforts. Use the live identifiers and the native spawn operation.
- Where supported, choose `fork_turns: "none"` for a fresh consultation.
  A full-history fork may inherit the model, effort, and earlier conclusion.
  Do not claim isolation when that context is present.
- Provide the [brief](../consultation.md#brief-template) in the message.
  Pass model and effort only when authorized and supported. A default that
  inherits the requester may work for a peer review. It cannot prove an
  upgrade. Do not change session settings to force a selection.
- Prefer a restricted read-only role. Verify effective permissions, including
  shell and connector access. Distinguish requested limits from enforcement.

## Return

Retain the agent ID and selection metadata. Use the exposed wait or message
channel to receive the final text. A timeout leaves the same work pending.
Clarify with the active agent or resume the same finished agent for missing
evidence when supported. Interrupt pending work if cancelled.

At a nesting limit, an authorized existing parent can relay the brief
and return the actual response to the original requester. Select relative
to the original requester and preserve approval, identity, and call limits.
If delegation itself is forbidden, no broker may bypass that restriction.
Follow [verification](../verification.md) on receipt.

[Codex subagent documentation](https://developers.openai.com/codex/subagents/)
