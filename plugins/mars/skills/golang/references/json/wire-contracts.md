# Compatibility tests

| Boundary | Test |
|---|---|
| Field selection | spelling, explicit names, embedded conflicts, required fields |
| Empty values | omitted, null, false, zero, empty string, empty list and map |
| Numeric | exact large IDs, quoted values, fractional input, overflow |
| Object input | unknown and duplicate members, invalid UTF-8, trailing values |
| Bytes | HTML escaping, ordering, newline, content type and signatures |

In v2 omitempty depends on the encoded JSON shape. Use omitzero for Go
zero-value semantics. Verify false and 0 explicitly. Nil slices and maps
default to empty collections. Byte slices have a distinct representation.
Decode into concrete integer types for exact IDs. Use an explicit presence
wrapper when missing and null must differ. Test failures after partial input.

Use semantic comparisons for unordered objects. Check exact bytes when
consumers depend on them. Deterministic output alone does not establish
protocol canonicalization. Keep golden files sanitized, versioned and
reviewed separately from test execution.
