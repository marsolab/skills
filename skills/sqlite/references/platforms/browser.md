# Browser and WASM

Select a VFS for the deployed browser and worker model. Probe OPFS access,
quota, persistence and private-mode behavior. Check whether the selected
build requires SharedArrayBuffer and cross-origin isolation. OPFS alone
does not promise desktop WAL or multi-tab concurrency.

Use a dedicated worker and serialize writes across tabs through a shared
owner or supported locking strategy. Test tab crashes, blocked upgrades,
eviction and reload. IndexedDB-backed VFS and in-memory sql.js with explicit
export have different persistence guarantees. Offer an export or server
sync path before relying on browser storage for unique data.
See [WASM persistence](https://sqlite.org/wasm/doc/trunk/persistence.md).
