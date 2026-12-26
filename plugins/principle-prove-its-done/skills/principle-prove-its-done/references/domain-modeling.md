# Model the Domain

Write the rule in the user's terms. Identify the entity, its possible
states, the events that change it, and the facts that must survive a change.
Confirm ambiguous rules before encoding them.

Use the smallest representation that preserves the rule. A local condition
may suffice. When several callers repeat the same decisions, give the
transition one owner. Protect shared changes at the point of persistence
if concurrent writers can bypass an in-memory check.

## Example

A ticket can close only after assignment. A closed ticket needs a resolution.

- **Avoid.** Let callers toggle separate assigned and closed flags.
- **Prefer.** Represent open, assigned, and closed tickets explicitly.
  Require a resolution in the close operation. Reject closing an open ticket.

## Check

Exercise every allowed transition and at least one forbidden transition.
Verify that rejected commands leave the original record unchanged. For
persisted state, reload the ticket and check its resolution.
