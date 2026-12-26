# Test the premise without changing the task

1. Separate the requested outcome, proposed method, and supporting evidence.
1. Check whether the method is mandatory, a suggestion, or a hypothesis.
1. Identify the smallest decision that resolves a conflict.

## Unsupported cause

“Add Redis because SQLite is slow” contains a diagnosis. If the cause is
unknown, explain that caching may leave lock contention unchanged. Check
whether Redis is required if that matters to the next step. Preserve it
when explicitly required. Leave measurement and design to the next phase.

## Incompatible requirements

“Delete a required field and preserve the current response contract” needs
a decision. Explain which clients could break. Ask whether to retain the
field for current clients or permit a breaking change. Do not silently
choose a priority or assume a versioned API is authorized.

## Evidence that can settle the question

“Which importer uses less memory?” calls for measurement. Preserve the
workload, output-equivalence requirement, and comparison method. Do not ask
the user to guess the winner or invent a threshold.
