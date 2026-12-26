# Configuration by workload

Read settings through the actual driver. Unknown PRAGMAs may silently do
nothing. Read values back. Preserve existing durability unless requirements
justify a change. Choose configuration with measured latency and recovery
objectives. See [PRAGMAs](https://sqlite.org/pragma.html).

| Workload | Starting decision | Verify |
|---|---|---|
| Financial or audit ledger | WAL + FULL on every writer on reliable local storage | power-loss guarantees, reconciliation, replay |
| Web API | WAL when supported, short serialized writes, bounded read pool | queue wait, p99, checkpoint lag |
| Mobile | framework-managed journal, bounded caches and batches | battery, background time, low storage |
| CLI | keep current mode, rollback journal for simple standalone use | startup latency and clean close |
| Analytics | read-only snapshot, stream results, allow disk spills | peak RSS, sort cost, freshness |
| Rebuildable cache | consider WAL + NORMAL if recent loss is acceptable | invalidation and rebuild time |
| Embedded | cap cache and temporary space, verify VFS locks | real hardware sync and flash wear |
| Job queue | durable enqueue, short claims, FULL for required persistence | crash replay, age of oldest ready job |

## Database initialization

Enable WAL once on an authorized writable handle outside transactions.
Check that journal_mode actually returns wal. WAL persists across opens.
Require local shared-memory and locking support. Avoid network filesystems,
sync folders and inheriting open handles across fork. Do not override
managed services, browser VFS or mobile framework settings blindly.

In WAL, FULL syncs commits. NORMAL can lose recent acknowledged commits on
power or OS failure. EXTRA gives no extra WAL protection. For rollback
journaling evaluate EXTRA for directory sync in DELETE mode. OFF risks
corruption. Check storage guarantees and backups separately.

## Per physical connection

- Enable foreign_keys before transactions and verify 1 on each pooled handle.
  Test cascades. REPLACE can delete an existing parent. Prefer targeted UPSERT.
- Set synchronous outside transactions. Pick busy_timeout in milliseconds
  within the total request budget. Installing it replaces a busy handler.
  Check foreign key and timeout settings after pool churn.
- Negative cache_size suggests KiB per database per connection at current
  page size. Budget aggregate hot caches, temporary sorts, driver buffers
  and resident mapped pages across handles. Measure RSS under concurrency.
- mmap_size is a window, not a reservation of resident memory. Start with
  driver defaults. Test VFS support and I/O errors. temp_store=MEMORY can
  exhaust memory. Changing temp_store can drop temporary objects.
- journal_size_limit controls retained journal size after reset. A pinned WAL
  can grow past it. wal_autocheckpoint counts pages per connection.

## WAL lifecycle

A long reader can pin frames. Track read duration and checkpoint progress.
Default autocheckpoint is commonly 1000 pages. For authorized maintenance
PASSIVE attempts work without waiting and returns busy, log and checkpointed
counts. Compare counts over time. Negative frame counts can mean no WAL.
FULL waits within busy handling, RESTART also waits for readers to permit
reuse, TRUNCATE additionally shrinks a successfully reset file. Check the
returned busy flag. Avoid blocking checkpoints on request paths.
See [WAL](https://sqlite.org/wal.html).
