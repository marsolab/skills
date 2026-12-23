# Custom JSON methods

Inventory MarshalJSON, UnmarshalJSON, MarshalJSONTo and UnmarshalJSONFrom
including pointer method sets and promoted methods. Check precedence on the
selected compiler with addressable values, map elements and nil pointers.
Avoid recursive delegation by encoding a dedicated wire struct.
Validate into a temporary value before committing receiver state.

For streaming methods consume or produce exactly one value with jsontext.
Using the same encoder or decoder preserves surrounding configuration.
Use type-specific marshal options at a boundary when a shared domain type
has several wire representations. Test nested records, malformed inputs,
receiver reuse and failure propagation. See [JSON v2](https://pkg.go.dev/encoding/json/v2).
