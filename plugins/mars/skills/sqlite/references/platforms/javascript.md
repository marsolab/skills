# JavaScript

Check the deployed Node runtime for node:sqlite or use better-sqlite3.
Bun offers bun:sqlite. Verify Deno compatibility and filesystem permissions.
Synchronous calls can block the event loop. Move long work to a worker
owning its connection. Reuse prepared statements and bind values.

```js
const insert = db.prepare("INSERT INTO events(payload) VALUES (?)")
const batch = db.transaction(rows => {
  for (const payload of rows) insert.run(payload)
})
batch.immediate(rows)
```

This example uses better-sqlite3. Select immediate explicitly when needed.
Keep callbacks synchronous. Verify BigInt handling above Number.MAX_SAFE_INTEGER.
For React Native check expo-sqlite or op-sqlite native build flags, extension
availability and transaction isolation across awaited calls on real devices.
