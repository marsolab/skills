# Rust

rusqlite suits a synchronous owner or a dedicated blocking worker.
Use transaction_with_behavior(TransactionBehavior::Immediate) for short
read-modify-write units. Drop statements before commit and propagate commit
errors. Never hold a connection mutex across an unrelated await.

With SQLx initialize every handle via SqliteConnectOptions and size the pool
explicitly. Test migration SQL and refresh query metadata against the same
schema in CI. Check the linked libsqlite3-sys version, bundled features,
extension policy and target binaries. Use a temporary file for pool tests.
