# Pagination

## Why not OFFSET

`LIMIT N OFFSET M` scans `N + M` rows and discards the first `M`.
Page 10 (offset 200) is fine; page 1000 (offset 20 000) reads 20 050
rows for every request. Cheap-to-start, expensive at scale, and
unstable when rows are inserted/deleted between page loads.

## Keyset / seek pagination

Order by a deterministic key, including the PK as a tie-breaker.
Carry the last row's values forward as a cursor.

```sql
-- first page
SELECT id, created_at, title
FROM posts
ORDER BY created_at DESC, id DESC
LIMIT 20;

-- next page: cursor = last row's (created_at, id)
SELECT id, created_at, title
FROM posts
WHERE (created_at, id) < (:cursor_at, :cursor_id)
ORDER BY created_at DESC, id DESC
LIMIT 20;
```

SQLite supports **row-value comparisons** since 3.15 — use them.
They compare lexicographically, so `(a, b) < (x, y)` means
`a < x OR (a = x AND b < y)`.

Matching index:

```sql
CREATE INDEX idx_posts_created_desc
    ON posts(created_at DESC, id DESC);
```

SQLite can scan the entire index in reverse. For mixed directions use
matching direction per key and expand the comparison into OR branches.
Prefer non-null immutable keys. Keep filters and collation consistent.

## Encoding the cursor

Hand the client an opaque token:

```python
import base64


def encode_cursor(created_at: int, id_: int) -> str:
    raw = f"{created_at}:{id_}".encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def decode_cursor(tok: str) -> tuple[int, int]:
    pad = "=" * (-len(tok) % 4)
    a, b = base64.urlsafe_b64decode(tok + pad).decode().split(":")
    return int(a), int(b)
```

Treat the token as opaque server-side — clients should never
parse it. If you need to change the order later, version the
cursor: `v1:1715512345:42`.

## Bidirectional pagination

Previous page: flip the comparator and the sort, then reverse the
results in app code.

```sql
SELECT id, created_at, title
FROM posts
WHERE (created_at, id) > (:cursor_at, :cursor_id)
ORDER BY created_at ASC, id ASC
LIMIT 20;
-- then reverse the rows before returning
```

To detect whether more pages exist, fetch `LIMIT N+1` and strip
the extra row.

## Totals and consistency

Base64 provides no authorization. Validate bounds and version, reapply tenant
filters and bind decoded values. Use the first displayed row to go backwards.
Mutable ordering keys may still skip or repeat rows across snapshots.
For stable exports use a bounded snapshot or materialize identifiers.
An exact COUNT can dominate latency. Fetch one extra row when only a next
page flag is needed. A transactional counter trades write work for fast reads.
