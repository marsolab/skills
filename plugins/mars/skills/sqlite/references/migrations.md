# Rehearse a schema change

Check the deployed [ALTER TABLE](https://sqlite.org/lang_altertable.html)
capabilities first. Prefer native rename, add or supported drop when safe.
ADD COLUMN allows a VIRTUAL generated column. A STORED addition requires a
rebuild. Test against the oldest supported runtime and a restored snapshot.

1. Check available space for the copy, indexes, journal and backup. Quiesce
   incompatible writers. Record user_version, application invariants and schema
   SQL including dependent views and triggers on other tables. Plan explicit
   column mappings, generated columns, identity keys and AUTOINCREMENT high
   water marks. Avoid renaming the original table first.
2. Use a dedicated idle connection. If the migrator starts its own transaction,
   arrange the FK change **before** it starts or use a separate migration
   runner. Never assume an in-transaction foreign_keys change took effect.
3. Inside the transaction drop affected views as needed, create a replacement,
   copy mapped data, drop the original, rename the replacement and restore
   dependencies in order. Compare counts, keys, totals and expected schema.
4. Fail on any FK violation. Verify integrity and application reads before
   rollout. Rehearse restore and version rollback with the application.

## Minimal Python example

For an accounts table with only id and balance, one named index and no views
or triggers. This changes the table to STRICT. Adapt dependencies explicitly.
Use explicit SQL transaction control and individual execute calls. Python
executescript can commit a pending transaction under legacy control.

```python
def migrate(db):
    if db.in_transaction:
        raise ValueError("migration requires an idle connection")
    previous = db.execute("PRAGMA foreign_keys").fetchone()[0]
    db.execute("PRAGMA foreign_keys=OFF")
    try:
        if db.execute("PRAGMA foreign_keys").fetchone()[0]:
            raise RuntimeError("FK enforcement still active")
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "CREATE TABLE new_accounts("
            "id INTEGER PRIMARY KEY, balance INTEGER NOT NULL) STRICT"
        )
        db.execute(
            "INSERT INTO new_accounts(id,balance) SELECT id,balance FROM accounts"
        )
        db.execute("DROP TABLE accounts")
        db.execute("ALTER TABLE new_accounts RENAME TO accounts")
        db.execute("CREATE INDEX by_balance ON accounts(balance)")
        if db.execute("PRAGMA foreign_key_check").fetchone() is not None:
            raise ValueError("foreign key violation")
        db.execute("PRAGMA user_version=2")
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise
    finally:
        db.execute(f"PRAGMA foreign_keys={previous}")
```

Discard the connection if rollback or restoration fails. Test the failure
path with an orphan row and a conversion error.
