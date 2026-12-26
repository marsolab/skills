# Python

Use sqlite3.connect(path, isolation_level=None) with legacy transaction
control, or autocommit=True on 3.12+ for explicit SQL BEGIN/COMMIT/ROLLBACK.
With autocommit=True the Python commit and rollback methods have no effect.
With autocommit=False a transaction is normally always open. Set foreign_keys
before entering that mode. The connection context manager does not close it.
Use contextlib.closing. Avoid executescript inside managed migrations.

Use one owner per connection. Disabling check_same_thread alone does not
serialize transaction ownership. aiosqlite queues individual calls per
connection, so isolate whole transactions between coroutines. SQLAlchemy
connect events can initialize each physical connection. Consider APSW
when low-level hooks are required. Test actual sqlite3.sqlite_version.
