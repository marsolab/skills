# Debug

Use for a reproduced failure or conflicting observations where the next
experiment is unclear. Describe expected and actual behavior, environment,
minimal input, relevant trace, attempted fixes, and their observed outcomes.
Keep suspected causes separate. Do not require arbitrary retries.

Request ranked hypotheses, what each predicts, and one low-risk experiment
that separates the leading causes. The requester performs authorized checks
and shares new evidence only when needed.

Example — Duplicate jobs appear after restart. Compare the durable job ID
and recipient log across a simulated interruption. Distinguish duplicate
enqueueing from retrying delivery before acknowledgement.
