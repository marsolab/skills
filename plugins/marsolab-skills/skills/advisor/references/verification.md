# Verify advice in the requesting context

1. Retrieve the full text. An agent ID, queued job, timeout, or link alone
   does not answer the question. Record the evidence snapshot and identity.
1. For `needs-context`, supply only the missing permitted facts to the same
   advisor. For an empty, irrelevant, or plan-only answer, request the missing
   analysis once. Stop if the same gap persists.
1. Compare the advice with the current revision, user requirements, and
   actual evidence. If the input changed, recheck the affected claims or
   send an updated snapshot. Do not rely on stale advice.
1. Reject unsupported claims and changes outside the allowed scope.
   Compare conflicting recommendations by their evidence. Prefer a small
   discriminating experiment to a vote.
1. For authorized work, the requester applies the smallest justified change
   and checks the actual result. For review-only work, return the proposed
   verification without editing. Under Mars, use Prove It's Done for checks
   and seek approval for a material change to the agreed plan.

## Lifecycle and limits

Keep one active consultation per question. Reuse advice for unchanged
evidence unless the user requests a fresh review. Wait again on the same
handle after a nonterminal timeout within the time budget. On cancellation
or terminal failure, stop waiting and disclose that no usable advice arrived.

If a blocker persists after validation, consider one further assignment
only when new evidence or a better fit can change the result. Recheck cost
and permissions. Count failed launches that created an assignment, brokered
work, and replacements against the same two-assignment limit. Do not reset
the count by switching modes. At the limit, report the missing decision,
evidence, or access. No persistent cache is required.

Report whether advice was accepted, adapted, rejected, or unavailable. Name
the evidence and any outstanding checks. The requester owns the result.
