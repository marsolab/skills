# Review

Use for an existing diff, design, migration, plan, or measurement. Establish
the intended contract and the exact snapshot. For code, cover staged and
unstaged changes plus relevant untracked files. Failed Git inspection
leaves a gap. An empty tracked diff says nothing about new files.

Prioritize findings by consequence. For each, identify the verified location,
trigger, impact, and a way to reproduce or check it. Separate demonstrated
bugs from open risks. If no issue is supported, report coverage and gaps.
Do not patch files or block work on unrelated preferences.

Example — For a migration that rebuilds a table, inspect the replacement
schema and dependent indexes. Suggest checking row counts, constraints,
and queries after migration on a copy.
