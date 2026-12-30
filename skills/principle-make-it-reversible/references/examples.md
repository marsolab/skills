# Make It Reversible examples

## Database migration

**Avoid.** Drop a column after checking only that a backup exists.

**Prefer.** Restore a consistent backup in isolation. Compare key records
and exercise the old reader. Plan how to retain later writes. Block the
drop if restoration fails. Keep the old column until readers migrate.

## Publishing a support bundle

**Avoid.** Upload raw logs and promise to delete them later.

**Prefer.** Generate a minimal local sample. Remove credentials and user
identifiers, inspect the final archive and verify the recipient. If sharing
is outside the approved scope, keep the sample local.
