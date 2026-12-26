# Detect capabilities

Probe the library the application loads, including mobile OS versions,
bundled libraries and the runtime used for migrations and restore.

```sql
SELECT sqlite_version(), sqlite_source_id();
PRAGMA compile_options;
PRAGMA journal_mode;
PRAGMA synchronous;
PRAGMA busy_timeout;
PRAGMA foreign_keys;
PRAGMA page_size;
PRAGMA module_list;
```

Compare numeric version tuples. Probe optional syntax on a disposable
database using the same driver, compile flags and registered functions.
Missing compile diagnostics are inconclusive. Unknown PRAGMAs may yield
no rows. Record the oldest reader and writer before choosing file features.

| Feature | Upstream floor or check | Alternative |
|---|---|---|
| Row value comparisons | 3.15 | expand lexicographic predicates |
| UPSERT | 3.24 | transactional update then conditional insert |
| Window functions | 3.25 | application grouping |
| VACUUM INTO | 3.27 | backup API |
| Generated columns | 3.31 | expression index or explicit maintenance |
| RETURNING, DROP COLUMN | 3.35 | short explicit transaction, rebuild |
| STRICT, table_list | 3.37 | explicit checks, schema query |
| unixepoch(), JSON operators | 3.38 | cast strftime, probe JSON support |
| SQLite JSONB | 3.45 | validated text JSON |
| Bounded optimize improvements | 3.46 | schedule statistics work explicitly |
| FTS5, R*Tree, dbstat, STAT4, sqlite-vec | build or extension dependent | test actual module or function |

For concurrent WAL writers and checkpoints, check the
[WAL-reset fix](https://sqlite.org/wal.html#walreset) before rollout.
Upstream 3.51.3 and later include it. Backports include 3.50.7 and 3.44.6.
Verify distributor patches from the source ID and vendor notes. For affected
builds upgrade or serialize writers and checkpoints on a single handle.
Track [release history](https://sqlite.org/changes.html) when revising gates.
