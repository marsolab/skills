# Diagnose before changing settings

Capture the original extended SQLite error, statement phase, version, driver
transaction policy, active readers, pool waits, other processes and recent
deployments. Reproduce on a file-backed copy with two independent handles.

| Symptom | Evidence | Targeted action |
|---|---|---|
| BUSY on begin | writer hold time and wait budget | shorten writes, bound queue and retry |
| BUSY_SNAPSHOT on upgrade | read snapshot predates another commit | replay the complete transaction |
| LOCKED | active cursor, schema DDL, shared cache | finish statements or separate owners |
| Go request stalls | pool waits while transaction holds sole handle | use tx throughout and close rows |
| WAL grows | oldest reader age, frame backlog and checkpoint errors | end leaked snapshots, check progress |
| Slow query after load | bind distribution, EQP, stats | compare plans and statistics on copy |
| FULL or IOERR | volume, quota, temp space, underlying error | stop retry loop and preserve evidence |
| READONLY | URI mode, parent permissions, recovery needs | verify ownership and deployment paths |
| CORRUPT or NOTADB | keys, file format, runtime and storage | isolate and follow recovery guide |

For a growing WAL log cursor open/close, transaction age and request owner
at application boundaries. A leaked iterator can keep an implicit transaction
alive. Observe checkpointed vs total frames during writes. A stable large
file can be reused. A growing backlog despite checkpoints suggests a pinned
reader or slow storage. Verify recovery after releasing the reader. Avoid
deleting sidecars or repeatedly forcing TRUNCATE.
