# Backup and recovery

Choose a recovery point objective (maximum lost changes) and recovery time
objective (maximum outage). Test with actual restore drills. Replicated
deletions can propagate, so retain independent historical snapshots.

## Snapshot

Use the [online backup API](https://sqlite.org/backup.html) for a live
database. Write to a fresh restricted staging directory with enough space.
Never overwrite the active database. This sample expects a trusted existing
source connection and an unused private destination path.

```python
import sqlite3
from contextlib import closing


def snapshot(source, destination):
    with destination.open("xb"):
        pass
    with closing(sqlite3.connect(destination)) as target:
        source.backup(target, pages=256, sleep=0.05)
        if target.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("snapshot integrity failure")
        if target.execute("PRAGMA foreign_key_check").fetchone() is not None:
            raise ValueError("snapshot FK violation")
```

Use a standard tuple row factory on the target. Under heavy writes backup
can restart. Bound the job externally, monitor progress and quarantine partial
outputs. VACUUM INTO a new file is another option when compacting is desired.
Check durability before publishing. Never copy a live main file alone or
copy changing sidecars sequentially. WAL can contain committed changes.
SHM is a rebuildable index under normal writable recovery conditions.

## Restore drill

1. Restore into isolation with the required keys, extensions and runtime.
   Validate snapshot identity, checksum and trusted provenance.
2. Run full integrity and FK checks, schema version checks and application
   reads. Compare totals, latest operation IDs and high-water marks against
   an independent record. Measure lost time and elapsed restore time.
3. For approved cutover stop all clients and fence the old writer. Preserve
   the entire old file set. Open the restored database at a clean location,
   never alongside stale journals. Smoke-test before reopening traffic.
   Account for new writes before considering rollback.

## Suspected damage

Stop writes, retain evidence and take a consistent filesystem snapshot
including journals. Rule out missing keys, unsupported schema and I/O faults.
Prefer a verified restore. Use sqlite3 .recover only on a disposable copy
into a new database as last-resort salvage. Review recovered SQL in isolation.
Reconcile missing, duplicated or resurrected data before reuse.
