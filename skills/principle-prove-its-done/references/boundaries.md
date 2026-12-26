# Boundary Discipline

Trace data from the caller to the first trusted operation. At each change
of trust, specify who parses input, checks permissions, enforces limits,
and translates failures. Check authorization against the requested resource.
Keep business rules in the domain operation so that all entry points honor
them. Avoid repeating identical parsing in every helper.

## Example

An import endpoint accepts a tenant ID and a file size in bytes.

- **Avoid.** Trust the tenant in the payload or treat a malformed size as zero.
- **Prefer.** Check tenant access using the authenticated identity. Reject
  invalid sizes and enforce the limit on the actual stream. Pass validated
  values to the importer. Return a useful error without leaking internals.

## Check

Try a valid import, a foreign tenant, a missing size, and a stream longer
than declared. Verify that rejected inputs produce no committed rows.
Simulate a storage failure and distinguish it from invalid input.
