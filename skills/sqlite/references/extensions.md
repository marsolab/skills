# Extensions and spatial search

Probe the actual build. JSON functions, FTS5, R*Tree, dbstat and sqlite_stmt
availability varies. Use sqlite_stmt to find busy prepared statements on the
current connection when available. spellfix1 requires a separate extension in
typical builds. sqlean offers additional text, UUID, math and statistics
functions. Prefer native features if deployment disallows dynamic libraries.

Loading an extension executes native code. Verify provenance, architecture,
ABI and deployment permissions. Prefer statically registered modules or the
driver API with a fixed trusted path. Disable loading immediately afterwards,
including on errors. Never let SQL input select a binary.

## R*Tree

```sql
CREATE VIRTUAL TABLE bounds USING rtree(id,min_x,max_x,min_y,max_y);
SELECT id FROM bounds WHERE min_x<=:east AND max_x>=:west
                        AND min_y<=:north AND max_y>=:south;
```

Synchronize the bounding boxes with source geometry inside each write
transaction. Split longitude queries crossing the antimeridian. Refine
candidates using exact geometry or geodesic distance. Rounding affects
containment checks. Finish scans before updating the tree.
See [R*Tree](https://sqlite.org/rtree.html).
