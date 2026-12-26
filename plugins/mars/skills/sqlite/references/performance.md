# Measure before tuning

1. Restore representative data including skew, tombstones and tenant sizes.
   Record hardware, filesystem, SQLite source ID, compile flags, PRAGMAs,
   pool size, journal, schema, stats and bind types. Keep durability fixed.
2. Separate cold start, warmed reads and mixed sustained load. Reopen alone
   does not clear OS caches. Include checkpoints, slow readers and contention.
   Record arrivals, queue time, execution and commit separately. Include
   errors, deadline misses and retries in the denominator.
3. Repeat runs changing one variable. Report throughput, sample size, p50,
   p95 and p99 from raw latencies, busy rate, peak RSS, storage and WAL
   growth. Avoid tail claims from small samples. Verify identical results.
4. Compare plans for hot and rare values. Include write amplification and
   rollback cost when proposing an index. Remove candidates only after
   checking unique semantics, collations, sort, partial predicates and plans.

## Statistics

sqlite_stat1 summarizes cardinality and average rows per key prefix.
STAT4 adds samples on enabled builds for skew. Check compile options and
actual statistics. Limited ANALYZE may omit STAT4. For SQLite 3.46+ consider
PRAGMA optimize=0x10002 on long-lived writable connection startup, optimize
periodically, after schema changes or before short-lived close. This can
write statistics. Schedule full ANALYZE only when justified. Recheck plans
afterward. See [ANALYZE](https://sqlite.org/lang_analyze.html).

## Storage and bulk work

Multiply page_size by page_count for logical bytes, by freelist_count for
reusable whole pages. dbstat groups B-tree pages and unused bytes per object.
Internal slack differs from free pages. Compare snapshots over time. Space
can be reused without shrinking the file. Plan VACUUM with sufficient free
space, downtime and backup. It can change implicit rowids. INCREMENTAL
auto_vacuum supports incremental_vacuum(N). Converting NONE on an existing
database requires a rebuild. FULL auto-vacuum can increase fragmentation.

For bulk loads reuse parameterized statements inside bounded transactions.
Size batches by writer latency and recovery cost. Respect the runtime variable
limit. For resumable imports commit a progress marker with each batch and
deduplicate on restart. Preserve constraints. Build optional secondary
indexes after an offline load when measurements justify it.
