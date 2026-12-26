# Swift and iOS

Use a GRDB DatabaseQueue for simple serialized access or DatabasePool for
concurrent snapshots. Reuse one owner per file. Use read for observations
and write for atomic changes. Keep network awaits outside transactions.
Register ordered DatabaseMigrator steps and test upgrades from shipped files.
Respect Core Data or SwiftData ownership of their private stores.

Use Application Support or the intended app group. Coordinate app extensions
and migrations. Check file protection on the directory, main file and newly
created sidecars with the device locked and before first unlock. Match the
required protection policy. Never sync an open file via iCloud Drive. Copy
a validated closed seed only on first install, then migrate the writable copy.
