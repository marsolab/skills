---
name: refine
description: >-
  Rewrite a draft prompt into a self-contained request for another agent.
  Use for /refine followed by a prompt, or when the user asks to improve a
  prompt and clarify what is missing.
metadata:
  version: "1.1.0"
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

For a draft with several open decisions, first pin down what the receiving
agent should deliver. A request to explore a migration can end with a
recommendation, a trial run, or migrated data. If the draft leaves that open,
ask through the form before getting into migration details.

Work through dependencies in the conversation. Keep track of what the user
has settled, what depends on it, and what they have ruled out. After each
answer, drop questions about discarded options and reconsider which remaining
choices would change the request. Stop once the next agent can act, even if
the work itself still involves decisions.

Use the kind of uncertainty to choose the next step.

- **Preference the user can express now.** Ask through the form if the answer
  would materially change the deliverable.
- **Fact or measurement.** Give the receiving agent the question to verify
  and the source or comparison that can answer it.
- **Preference that needs an example.** If the user needs to see alternatives
  to choose, write that review point into the prompt. Specify what to show
  and whose choice to wait for.
- **Missing prerequisite.** If a decision depends on access, an input, or
  someone else's action, name the prerequisite and the decision it unlocks.
  Leave it conditional until it is available.

Keep this decision map within the conversation. The handoff is the prompt
itself. For example, if a user wants to choose a layout after seeing it, the
prompt can ask for two sketches using the same content and a pause for their
selection. The refinement session ends when that request is ready.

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
when grounded in the task. Tie any requested comparison to the user's goal.
Keep the original scope and distinguish known facts from things to establish.
Return the rewritten prompt on its own, ready to paste into a fresh session.
