# Data invariants

Use STRICT when supported by all clients. It accepts INTEGER, INT, REAL,
TEXT, BLOB and ANY, including lossless coercions. CHECK can pass on NULL,
so declare NOT NULL separately. Index child FK columns and ensure parent keys
match a unique constraint including collations. Test cascade and restrict.

## Identity and values

INTEGER PRIMARY KEY normally aliases the rowid. B-tree seeks are logarithmic.
AUTOINCREMENT prevents automatic reuse of committed rowids at extra cost,
without guaranteeing gapless IDs. WITHOUT ROWID can save a second tree for
narrow composite primary keys. Wide keys enlarge secondary indexes. Check
incremental blob access and last_insert_rowid requirements first.

Use UTC integer timestamps with explicit units or normalized fixed-width
UTC text. Use integer minor units plus currency and scale for money.
Define rounding and conversion at boundaries. Guard 64-bit limits before
arithmetic (overflow can promote to REAL). Reconcile balanced ledger entries
within one transaction and enforce unique idempotency keys.

## JSON and generated columns

```sql
CREATE TABLE events(
    id INTEGER PRIMARY KEY,
    payload TEXT NOT NULL CHECK(json_valid(payload)),
    kind TEXT GENERATED ALWAYS AS (payload ->> '$.kind') VIRTUAL NOT NULL
) STRICT;
CREATE INDEX event_kind ON events(kind);
```

VIRTUAL computes on read and can be indexed. STORED computes on write and
requires a new table to add. Check json_type when JSON null and missing keys
must differ. [SQLite JSONB](https://sqlite.org/json1.html) is an opaque BLOB.
Use jsonb() for conversion, json_valid(value,8) for strict JSONB validation
on supported builds, json() for interchange. Measure parsing savings.
Object lookups can still be linear.

## Application patterns

- Multi-tenancy. For one file per tenant, map authorized tenant IDs to
  controlled paths, bound open pools and track schema version, backup and
  restore per file. For shared tables include tenant_id in unique constraints,
  composite FKs and every scoped query. Test cross-tenant isolation.
- Event sourcing. Enforce UNIQUE(stream_id, sequence), check expected version
  inside the append transaction and update projections atomically or by
  replayable offsets. Rebuild projections from immutable versioned payloads.
- Outbox. Insert the event with the domain change in the same file and
  transaction. Dispatch after commit with stable deduplication keys. Track
  delivery independently from business state.
- Offline-first. Keep local mutations and outbound operations atomic. Persist
  remote cursors with applied changes. Deduplicate operation IDs, specify
  conflict policy per field and retain tombstones through the offline window.
  Test reordered delivery and replay across schema upgrades.
