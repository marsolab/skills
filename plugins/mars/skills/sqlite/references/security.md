# Trust boundaries

Bind data, allowlist identifiers and sort directions, restrict ATTACH and
avoid executing imported SQL. Treat filenames as paths, never user-supplied
SQLite URIs. Redact SQL literals, query bindings, schema defaults and paths
from shared reports. Escape FTS excerpts before rendering.

For untrusted files use a patched engine in a disposable process with no
secrets, no network, limited filesystem access and CPU, time and memory
limits. Open a consistent copy read-only. Disable trusted_schema before
schema access and extension loading throughout. Use defensive mode when
available. Restrict SQL length, expression depth, attached DBs, result size
and VM work via driver limits, authorizer and progress callback. Keep
application functions away from hostile schemas. Read-only mode alone
cannot bound resource use. Avoid immutable=1 on a changing database.
See [SQLite security guidance](https://sqlite.org/security.html).

For SQLCipher verify the actual encrypted driver and compatible format.
Obtain keys through platform secret storage, initialize each connection
before schema reads and test wrong-key failure. Keep secrets out of CLI
arguments and logs. Protect backups, temporary files and sidecars. Test
rotation and restore with a separate copy. Stock sqlite3 tools cannot
validate an encrypted file. secure_delete alone does not erase WAL,
snapshots or underlying media.
