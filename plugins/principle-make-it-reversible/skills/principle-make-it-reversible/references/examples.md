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

## A one-line rollout

**Avoid.** Treat a small diff as proof of low impact.

**Prefer.** Treat global production routing as High. Preview with limited
access, verify rollback and start with a small cohort. Pause at the agreed
error threshold.
