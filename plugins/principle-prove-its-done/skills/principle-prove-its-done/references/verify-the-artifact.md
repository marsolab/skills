# Verify the Artifact

Trace the intended revision through the build, publication and download.
Check the version, target platform, contents and consumer-visible behavior.
Keep evidence from the destination separate from local build evidence.

**Avoid.** Accept a green release job or a matching filename as proof.

**Prefer.** Resolve the release tag, download the actual ZIP and compare
its inventory and file contents to the expected distribution from the same
revision. Open a bundled guide through the intended reader in isolation.

## Check

Confirm the target and revision again if another release ran concurrently.
If access is missing, state which local checks passed and which remote
checks remain blocked. Do not publish again to prove an upload happened.
