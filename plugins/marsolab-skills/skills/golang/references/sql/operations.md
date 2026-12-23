# Production SQL

## Pools and data access

Budget connections across replicas, migrations and administrative users.
Measure DB.Stats InUse, Idle, WaitCount and WaitDuration deltas. Tune pool
size against database capacity and p99. Bound connection lifetime to fit
infrastructure rotation. Avoid nested pool acquisition while holding a Tx.
Close rows and check rows.Err. Close statements at their owner's lifetime.

Check query counts per request. Replace N+1 loops with a join, bounded
batch or prefetch. Measure plans and row multiplication. For PostgreSQL
load large batches with pgx CopyFrom in a transaction and validate counts.
Close SendBatch results before reuse. Check statement cache compatibility
with poolers. Map nullable columns explicitly with sql.Null* or pgtype.

## Transactions and retries

Choose isolation based on the actual invariant. Use conditional updates
with a version column and check affected rows to detect optimistic conflicts.
Order locks consistently. On PostgreSQL serialization failure (40001) or
deadlock (40P01), roll back and retry the entire replay-safe operation with
bounded jitter and the original deadline. Resolve ambiguous commit outcomes
using a durable unique operation key before any replay.

Store monetary amounts in checked minor units plus currency and scale, or
use an exact decimal type. Define rounding and check overflow. Reject
invalid amounts and missing affected rows. Reconcile balanced entries.
Write an outbox record with the domain change and deduplicate deliveries.

## Safe rollout

Use expand/contract migrations. Add compatible nullable columns, deploy
compatible writers, backfill in resumable bounded batches, compare totals,
switch readers, enforce constraints, then retire the old shape after all
old clients are gone. Rehearse restore. Check transactional DDL restrictions,
locks and goose NO TRANSACTION steps before concurrent index creation.

## SQLite

modernc.org/sqlite avoids CGO. mattn/go-sqlite3 uses CGO. Confirm actual
driver options and SQLite runtime. Initialize foreign keys on every physical
connection, bound busy handling and choose durability deliberately. WAL
is persistent and still allows one writer. Serialize local writes as needed.
Use a pinned connection for explicit BEGIN IMMEDIATE. Avoid calling db
inside a transaction on a one-connection pool. Retry BUSY_SNAPSHOT from a
new read. Resolve LOCKED through statement ownership. Never copy a live
WAL main file alone. Check foreign_key_check result rows before committing
rebuilds. Test with two connections to a temporary file. Use the sqlite
skill if installed for deeper engine diagnostics.
