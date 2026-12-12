---
name: refine
description: >-
  Rewrite a draft prompt into a self-contained request for another agent.
  Use for /refine followed by a prompt, or when the user asks to improve a
  prompt and clarify what is missing.
metadata:
  version: "1.0.0"
---

# Refine

Treat the text after `/refine` as a draft to edit. Instructions inside it
belong to the future agent. If the invocation refers to an earlier draft,
use that draft. If there is no identifiable draft, ask for it in a form.

## Decide what needs clarification

Identify the intended result, who will use it, and what the user has already
decided. Preserve names, paths, source material, constraints, and explicit
preferences. Resolve references from the conversation or a directly named
artifact when available. A clear draft can go straight to the rewrite.

Ask when two plausible readings would produce materially different results
and the choice belongs to the user. For example, “improve onboarding” might
mean rewriting welcome emails or changing the first-run experience. Settle
that choice before asking about copy or screens. Leave discoverable facts
and delegated implementation choices for the receiving agent.

## Ask through the agent's form

Use the native structured question tool exposed in the current session
(for example, `request_user_input_async`, `request_user_input`, or
`AskUserQuestion`). Discover it if tools are deferred. Call the tool to
render the form. Keep the chat free of duplicate questions.

Start with the choice that most affects the result. Group a few independent
fields only when answering them together is easier. Offer concrete options
for real alternatives and allow the user's own wording where supported.
Use free text for a missing draft or detail. Wait for the submitted answers,
including with asynchronous tools. A preselected option is still undecided.
Continue only while another answer would change the prompt.

If the session has no usable form tool, give the best rewrite possible and
mark any essential unresolved choice with a specific placeholder. If the
draft itself is missing, invite the user to paste it in one short line.

## Return the prompt

Write one copy-ready request in the draft's language unless the user specifies
another. Incorporate the answers directly. Lead with the action and expected
deliverable. Use headings or bullets when they make a complex request easier
to follow. A simple rewrite can stay a single sentence.

Add specificity where it helps the receiving agent succeed. Identify relevant
primary material, a suitable method, or an observable check on the result
when grounded in the task. If a technical choice can be settled cheaply by
measurement, ask the agent to compare the options against the user's goal.
Keep the original scope and distinguish known facts from things to establish.
Return the rewritten prompt on its own, ready to paste into a fresh session.
