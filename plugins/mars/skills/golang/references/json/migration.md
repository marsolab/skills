# Migrate one wire contract at a time

1. Run json-audit --workspace. Classify owned packages, tests, wrappers,
   third-party calls, generated clients and vendored sources. The AST walk
   excludes vendor, hidden directories, testdata and nested modules. Explicitly
   include owned modules and inspect unusual codec imports with gopls.
2. Capture request and response fixtures from the current implementation.
   Include missing fields, unknowns, duplicate names, case variants, null,
   empty collections, large integers, escaping and trailing data.
3. Run json-audit --preview. Each Patches entry is a module-relative unified
   diff for a simple v1 import. Review with the source and run git apply
   --check on the selected patch before applying it from the module root.
   Previews do not prove semantic equivalence. Inspect aliases, dot imports,
   local shadowing, raw messages, wrappers and nested custom method calls.
4. Use explicit v2 options, DTOs and custom methods for the required wire
   shape. Migrate owned generators and regenerate. Avoid modifying third-party
   libraries just for their internal codec. Keep reorganizations separate.
5. Run affected callers, golden tests, fuzz seeds and every supported compiler
   configuration. Run json-audit --fail-legacy again. Review tags and
   generated findings even when the gate passes. Report remaining blockers.

## Apply a reviewed preview

For a single module in Git, review the complete generated diff. Use jq or
an equivalent JSON reader to preserve patch bytes. This step changes source
files. Use it only for an authorized migration with v2 available.

```bash
set -o pipefail
"$GO_SKILL/scripts/go-skill" json-audit --preview . |
    jq -j '.modules[].Patches[]' > candidate.diff
# Review candidate.diff, then apply the exact approved file.
"$GO_SKILL/scripts/go-skill" json-audit --apply-reviewed candidate.diff .
git diff
```

Choose an unused private patch path. The tool rescans and requires the
patch to equal all current candidates. It checks Git applicability before
editing. A syntactic import swap can change wire semantics. Run tests before
committing. Migrate wrappers and unsupported cases manually.
