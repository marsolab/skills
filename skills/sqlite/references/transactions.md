# Transactions and isolation

One writer per database file. Serialize local writes when contention warrants
it. Other processes can still win the lock. Use autocommit for one atomic
statement, a short IMMEDIATE transaction for read-modify-write, and a read
transaction for a stable multi-query snapshot. DEFERRED acquires locks on use.
EXCLUSIVE behaves like IMMEDIATE in WAL, but can exclude readers in rollback
mode. Finish cursors (including RETURNING) before commit.

A WAL reader sees its original snapshot until it ends the transaction.
SQLITE_BUSY_SNAPSHOT requires restarting from a fresh read. A busy handler may
be bypassed to avoid deadlock. SQLITE_LOCKED often means an unfinished cursor
or shared-cache conflict. Resolve that ownership problem before retrying.
A busy COMMIT with the transaction still active can itself be retried.
The example instead rolls back and replays the whole unit.

## Bounded Python writer

Python 3.11+, exclusive use of an idle connection with explicit SQL transaction
control. The callback may be repeated. Keep external effects out, close all
cursors, never manage the transaction in the callback and return materialized
results. This helper owns the connection's busy handler during the call. Use
a dedicated connection without a custom handler. The deadline limits waits
and retries, not the duration of the callback or filesystem operations.

```python
import random
import sqlite3
import time


def write(conn, fn, *, budget=1.0, attempts=5):
    if conn.in_transaction or attempts < 1 or not (0 < budget < float("inf")):
        raise ValueError("need an idle connection and positive limits")
    previous = conn.execute("PRAGMA busy_timeout").fetchone()[0]
    deadline = time.monotonic() + budget
    conn.execute("PRAGMA busy_timeout=0")
    try:
        for i in range(attempts):
            if time.monotonic() >= deadline:
                raise TimeoutError("writer deadline exceeded")
            try:
                conn.execute("BEGIN IMMEDIATE")
                value = fn(conn)
                conn.execute("COMMIT")
                return value
            except BaseException as exc:
                if conn.in_transaction:
                    conn.execute("ROLLBACK")
                code = getattr(exc, "sqlite_errorcode", 0)
                if (
                    not isinstance(exc, sqlite3.OperationalError)
                    or (code & 255) != sqlite3.SQLITE_BUSY
                    or i + 1 == attempts
                ):
                    raise
                left = deadline - time.monotonic()
                if left <= 0:
                    raise
                ceiling = min(left, 0.01 * 2 ** min(i, 5))
                time.sleep(random.uniform(ceiling / 2, ceiling))
    finally:
        conn.execute(f"PRAGMA busy_timeout={previous}")
```

Discard connections after failed cleanup. For nested work use SAVEPOINT unit,
ROLLBACK TO unit on failure, then RELEASE unit. RELEASE inside an outer
transaction does not make the changes durable. Retry at the outer boundary.
See [transactions](https://sqlite.org/lang_transaction.html) and
[result codes](https://sqlite.org/rescode.html).
