# Make Operations Idempotent

Define the identity of one logical request and its intended effects.
Distinguish retries from a second legitimate request. Read durable state
on recovery. Make the decision to claim work atomic when workers race.

## Example

A worker writes a receipt and sends a notification.

- **Avoid.** Send again whenever a local completion flag is missing.
- **Prefer.** Store the receipt and pending notification together. Use a
  stable delivery key when the provider supports deduplication. Reject a
  reused key with conflicting content. If delivery is uncertain and the
  provider cannot deduplicate, reconcile before resending.

## Check

Use an isolated store and fake recipient. Capture a normal run. Repeat it,
race two workers, and interrupt the job before and after each durable write
and after delivery but before acknowledgement. Resume from stored state.
Compare the final records and the recipient's delivery log with the normal
run. Confirm that a separate request still works. Do not promise exactly
one external effect without evidence from the receiving system.
