---
name: sqlite
description: >-
  Design, migrate, tune and troubleshoot SQLite databases in apps, services
  and CLI tools. Use for SQLite schemas, SQL plans, WAL and lock contention,
  durability, backup and recovery, driver configuration, queues, FTS5 and
  local-first storage. Includes read-only Python diagnostics.
metadata:
  version: "1.3.0"
  tags: "sqlite, database, sql, wal, fts5, litestream, turso, libsql, sqlcipher, mobile, embedded"
---

# SQLite

Start with the requested outcome and the application's existing driver.
Open only the references relevant to this task. Resolve paths from this
skill directory. No other skill is required.

## Establish constraints

- For design, identify the data owner, storage medium, write contention,
  tolerance for lost commits and recovery target. Local transactions allow
  one writer per database file. For independent writers on multiple hosts,
  consider a database service. Avoid live databases in file-sync folders.
- For diagnosis, capture the actual library, transaction boundaries, connection
  settings and failing statement. A system CLI may use a different engine.
  Check [compatibility](references/compatibility.md) before using optional
  modules, newer SQL or concurrent WAL checkpoints.
- For changes, preserve app semantics, driver conventions and durability.
  Reproduce on a disposable file or verified snapshot. Separate observations
  from proposed changes. Avoid live maintenance during a read-only audit.

## Choose a task

| Task | Read |
|---|---|
| Identity, constraints, money, JSONB, multi-tenancy, outbox, event sourcing, offline sync | [Schema design](references/schema-design.md) |
| WAL, durability profiles, pooling, memory and checkpoints | [Connection settings](references/pragmas-and-connection.md) |
| Isolation, savepoints, busy handling and Python retry | [Transactions](references/transactions.md) |
| Schema changes and FK-safe rebuilds | [Migrations](references/migrations.md) |
| Index shape, query plans, recursive CTEs, windows | [Queries](references/indexes-and-queries.md) |
| Statistics, benchmarks, bulk loading, fragmentation | [Performance](references/performance.md) |
| Locked database, WAL growth or I/O failures | [Troubleshooting](references/troubleshooting.md) |
| Stable cursors and counts | [Pagination](references/pagination.md) |
| Atomic claims, leases, retries and dead letters | [Queues](references/job-queues.md) |
| Full-text, trigram, vectors and hybrid ranking | [Search](references/fts5-and-vector-search.md) |
| Spatial queries and native modules | [Extensions](references/extensions.md) |
| Snapshots, restore drills or damaged files | [Recovery](references/backup-and-recovery.md) |
| Litestream, Turso, D1 and consensus | [Replication](references/replication.md) |
| Hostile inputs, resource limits and SQLCipher | [Security](references/security.md) |

For driver behavior select [Go](references/platforms/go.md),
[Python](references/platforms/python.md),
[JavaScript and React Native](references/platforms/javascript.md),
[Rust](references/platforms/rust.md), [Swift](references/platforms/swift.md),
[Android](references/platforms/android.md) or
[browser WASM](references/platforms/browser.md).

## Local diagnostics

Use Python 3.11+ with SQLite 3.38+ on a trusted existing local database.
Use absolute database paths if running from the skill directory. These
standard-library commands open mode=ro with query_only and trusted_schema
disabled. SQLite can still create or update WAL shared-memory sidecars.
For forensic work use an isolated copy. Custom collations, SQLCipher,
extensions and schema functions may require the application driver.

```bash
python3 scripts/inspect.py app.db --json
python3 scripts/analyze.py app.db --sql 'SELECT * FROM orders WHERE user_id=?' --params '[42]'
python3 scripts/verify.py app.db --table orders --user-version 2
```

- [Inspect](scripts/inspect.py) reports schema SQL, build options, logical
  pages, files, overlapping index prefixes and possibly unindexed child
  keys. Add --dbstat for a page walk when available. Heuristics require
  plan and constraint review. File sizes can change outside the snapshot.
- [Analyze](scripts/analyze.py) prepares EXPLAIN QUERY PLAN for one SELECT
  or WITH statement without running the query. Bind a JSON array or object.
  Use representative nonsecret values. A scan or sort alone proves no defect.
- [Verify](scripts/verify.py) checks schema readability and optional exact
  table names and user_version. Request --quick or --full for page checks,
  and --foreign-keys separately. These can scan the entire database and
  hold read snapshots. FK reports include at most 100 violations.
- Output is formatted JSON by default, compact with --json. Exit status 0
  means requested checks passed, 1 means a failed invariant, 2 means an
  invocation or runtime error. Redact DDL, identifiers and paths before sharing.

## Verify the result

For writes, test rollback on failure and contention with separate file-backed
connections. Keep external effects outside replayed transactions. For schema
changes, fail before commit on any foreign_key_check row and verify dependent
objects. For search over existing content, rebuild FTS5 and test old rows.
For performance, compare identical results and tail latency at equal durability.
For backups, verify an isolated restore. Report what ran, observed limitations
and the remaining risk.

In the source checkout, run `python3 -B -m unittest discover -s evals`
from this directory. Review agent decisions with `evals/scenarios.json`.
Plugin archives omit the evaluation suite.
