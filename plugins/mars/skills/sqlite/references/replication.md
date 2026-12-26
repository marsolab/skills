# Replication decisions

| Need | Candidate | Failure drill |
|---|---|---|
| Recover a local primary from object storage | Litestream | interrupt uploads, restore a chosen point |
| Local reads with remote primary | Turso/libSQL supported replica client | disconnect, resync, check read-your-writes |
| Managed edge SQL | Cloudflare D1 | test session consistency, limits and retries |
| Replicated writes through a consensus leader | rqlite or dqlite | lose quorum, fence former leader |

For [Litestream](https://litestream.io/) pin the deployed version, generate
configuration for that version, restrict object credentials and validate
retention and encryption. Track age of the latest restorable commit. A sync
interval alone cannot guarantee recovery lag. Restore to a fresh path before
promoting a replacement. Backup replication alone provides no failover.

For [Turso](https://docs.turso.tech/) confirm actual client, sync direction,
write routing and offline support. For [D1](https://developers.cloudflare.com/d1/)
check service limits, supported statements, session bookmarks and transaction
APIs. Avoid assuming access to local PRAGMAs, file locks or loadable modules.
Test schema rollout against lagging readers. Use stable request IDs on retries.

For consensus evaluate quorum placement, leader latency, read consistency
and recovery without quorum. A single SQLite file on a shared network mount
is unsuitable for coordinating independent writers on different hosts.
