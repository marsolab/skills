# Query planning

Start with actual predicates, order, projected columns and bind types. Put
selective equality constraints in the usable left prefix. After the first
range, later columns may filter or cover without narrowing the seek.
Compare filtering first with preserving order for small LIMIT. A reverse
scan reverses all key directions. Match collation and mixed sort directions.

```sql
CREATE INDEX feed ON posts(author_id,created_at DESC,id DESC,title)
    WHERE deleted_at IS NULL;
EXPLAIN QUERY PLAN
SELECT id,created_at,title FROM posts
WHERE author_id=? AND deleted_at IS NULL AND created_at>?
ORDER BY created_at DESC,id DESC LIMIT 20;
```

Trailing title makes the index covering. Measure extra bytes and write cost.
Partial indexes need a predicate the planner can prove. Avoid assuming a
bound status matches a literal in the partial predicate. A unique partial
index can enforce one active email while permitting archived duplicates.

```sql
CREATE UNIQUE INDEX live_email ON users(lower(email))
    WHERE deleted_at IS NULL;
SELECT id FROM users WHERE deleted_at IS NULL AND lower(email)=lower(?);
```

Match deterministic indexed expressions syntactically. Built-in lower and
NOCASE have limited Unicode coverage. Choose explicit normalization for
international identifiers. Prefix LIKE requires compatible collation and
pattern. For infix use FTS5 trigram where supported. Use timestamp ranges
instead of wrapping indexed values in date functions.

## Read the plan

SEARCH narrows a range. SCAN can be optimal for broad predicates, small
tables or ordered index traversal. COVERING avoids a table lookup. TEMP
B-TREE indicates sort, grouping or deduplication work. Automatic indexes
on repeated queries suggest testing a persistent index. Compare times and
rows before changing anything. EQP text depends on SQLite version.
INDEXED BY is a hard requirement. Avoid forcing it for normal tuning.
OR can use multiple indexes. UNION ALL may introduce duplicates.

## Recursive and window queries

```sql
WITH RECURSIVE reachable(id) AS (
    VALUES(:root)
    UNION
    SELECT e.child FROM edges e JOIN reachable r ON e.parent=r.id
    LIMIT 10001
)
SELECT id FROM reachable ORDER BY id;
```

UNION deduplicates node IDs across cycles. Index edges(parent,child). Treat
the extra row as possible truncation. Including depth in the recursive key
changes cycle detection and requires an explicit bound.

```sql
WITH ranked AS (
    SELECT id,author_id,row_number() OVER (
        PARTITION BY author_id ORDER BY created_at DESC,id DESC
    ) AS position FROM posts WHERE deleted_at IS NULL
)
SELECT id FROM ranked WHERE position<=3 ORDER BY author_id,position;
```

For running totals use an explicit ROWS frame and deterministic tie-breaker.
See [query planner](https://sqlite.org/queryplanner.html).
