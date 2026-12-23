# Go

Use existing database/sql integration. modernc.org/sqlite avoids cgo,
mattn/go-sqlite3 uses cgo. DSN switches differ. With modernc configure
each newly opened handle via repeated _pragma parameters.

```go
db, err := sql.Open("sqlite", "file:app.db?_pragma=foreign_keys(ON)&_pragma=busy_timeout(250)")
if err != nil {
    return err
}
db.SetMaxOpenConns(1)
if err := db.PingContext(ctx); err != nil {
    db.Close()
    return err
}
```

Import the driver and close the pool at shutdown. The timeout is illustrative.
Use one writer pool when serialization helps and a separate bounded mode=ro
pool for measured read concurrency. Check db.Stats wait duration. A single
Exec on the pool cannot initialize future handles. Verify DSN and transaction
lock options for the pinned driver. Never issue BEGIN and COMMIT on unpinned
pool calls. Use a Tx or dedicated Conn. Close rows, check rows.Err and commit
errors. Use sqlc WithTx and keep goose transaction boundaries explicit,
particularly for FK changes. Test cancellation and concurrent processes.
