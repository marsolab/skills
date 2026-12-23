# Durable queue with expiring leases

SQLite 3.38+ here. One job row per logical operation. Supply a stable unique
operation key, a fresh unpredictable lease token per claim and a positive
lease duration in seconds. Use the database clock consistently. A lease is
valid through times strictly before its expiry. Consider clock jumps.

## Schema

```sql
CREATE TABLE jobs (
    id INTEGER PRIMARY KEY,
    operation TEXT NOT NULL UNIQUE,
    queue TEXT NOT NULL DEFAULT 'default',
    payload TEXT NOT NULL,
    priority INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'queued'
        CHECK(status IN ('queued','running','done','dead')),
    run_after INTEGER NOT NULL DEFAULT (unixepoch()),
    attempts INTEGER NOT NULL DEFAULT 0,
    max_attempts INTEGER NOT NULL DEFAULT 5 CHECK(max_attempts > 0),
    lease_token TEXT UNIQUE,
    expires INTEGER,
    last_error TEXT,
    CHECK(attempts BETWEEN 0 AND max_attempts),
    CHECK(status <> 'queued' OR attempts < max_attempts),
    CHECK((status='running') = (lease_token IS NOT NULL)),
    CHECK((status='running') = (expires IS NOT NULL))
) STRICT;
CREATE INDEX claim_jobs ON jobs(queue,priority DESC,run_after,id)
    WHERE status='queued';
CREATE INDEX expired_jobs ON jobs(expires) WHERE status='running';
```

## Claim

```sql
UPDATE jobs SET status='running', attempts=attempts+1,
    lease_token=:token, expires=unixepoch()+:ttl
WHERE id=(
    SELECT id FROM jobs WHERE queue=:queue AND status='queued'
        AND run_after<=unixepoch() AND attempts<max_attempts
    ORDER BY priority DESC,run_after,id LIMIT 1
) AND :ttl>0
RETURNING id,operation,payload,attempts,lease_token,expires;
```

Drain RETURNING and commit before starting work. No row means no claim.
Poll with bounded jitter. Process-local hooks can miss external commits.
Consider aging priorities if low-priority jobs starve.

## Heartbeat

```sql
UPDATE jobs SET expires=unixepoch()+:ttl
WHERE id=:id AND status='running' AND lease_token=:token
  AND expires>unixepoch() AND :ttl>0 RETURNING expires;
```

## Complete

```sql
UPDATE jobs SET status='done', lease_token=NULL, expires=NULL
WHERE id=:id AND status='running' AND lease_token=:token
  AND expires>unixepoch() RETURNING id;
```

## Fail

```sql
UPDATE jobs SET status=CASE WHEN attempts>=max_attempts THEN 'dead'
                            ELSE 'queued' END,
    run_after=unixepoch()+(1 << min(attempts,10)),
    last_error=:error, lease_token=NULL, expires=NULL
WHERE id=:id AND status='running' AND lease_token=:token
  AND expires>unixepoch() RETURNING status;
```

## Sweep

```sql
UPDATE jobs SET status=CASE WHEN attempts>=max_attempts THEN 'dead'
                            ELSE 'queued' END,
    last_error='expired', lease_token=NULL, expires=NULL
WHERE id IN (SELECT id FROM jobs WHERE status='running'
             AND expires<=unixepoch() ORDER BY expires LIMIT 100);
```

Run periodically. Inspect dead jobs before deliberately resetting attempts
and scheduling another run with a conditional update on status='dead'.
Redact errors. Retain deduplication records beyond the retry horizon.

A zero-row heartbeat, completion or failure means ownership was lost.
Stop that worker. The token fences **database updates** only. A crash after
delivery but before completion can cause duplicate delivery. For at-least-once
processing use operation as the downstream idempotency key across retries,
or require downstream enforcement of a monotonic fencing sequence. Commit
domain changes and enqueue together for a transactional outbox.
